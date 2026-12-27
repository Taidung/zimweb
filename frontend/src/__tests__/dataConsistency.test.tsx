import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import fs from "node:fs";
import path from "node:path";

const mockPost = vi.fn();
const mockGet = vi.fn();
vi.mock("@/lib/api-client", () => ({
  apiClient: {
    get: (...args: any[]) => mockGet(...args),
    post: (...args: any[]) => mockPost(...args),
  },
}));

import { ListeningPracticeStudio } from "@/components/ListeningPracticeStudio";
import { SpeakingPracticeStudio } from "@/components/SpeakingPracticeStudio";

describe("Cross-Layer Frontend Data Consistency", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("ListeningPracticeStudio invokes onPracticeCompleted only on successful submit", async () => {
    mockGet.mockResolvedValue({
      sets: [
        {
          id: "lis-set-sec1-housing",
          section: "Section 1",
          level: "Band 4.5–5.5",
          title: "Housing",
          topic: "Accommodation",
          duration_minutes: 6,
          transcript: "Receptionist: 195 pounds.",
          questions: [{ id: "lis1-q1", question_type: "SHORT_ANSWER", prompt_text: "Rent?" }],
        },
      ],
    });
    mockPost.mockResolvedValue({
      set_id: "lis-set-sec1-housing",
      title: "Housing",
      score: 1,
      total: 1,
      accuracy_percent: 100,
      estimated_band: 7.5,
      provenance: "OBJECTIVE_KEY",
      transcript: "Receptionist: 195 pounds.",
      results: [
        {
          question_id: "lis1-q1",
          user_answer: "195",
          correct_answer: "195",
          is_correct: true,
          explanation: "Correct",
        },
      ],
    });

    const onCompleted = vi.fn();
    render(<ListeningPracticeStudio onPracticeCompleted={onCompleted} />);

    await waitFor(() => expect(screen.getByPlaceholderText(/Nhập đáp án ngắn/i)).toBeTruthy());
    fireEvent.change(screen.getByPlaceholderText(/Nhập đáp án ngắn/i), { target: { value: "195" } });
    fireEvent.click(screen.getByRole("button", { name: /Nộp & Chấm Điểm Listening/i }));

    await waitFor(() => expect(onCompleted).toHaveBeenCalledTimes(1));
  });

  it("SpeakingPracticeStudio invokes onPracticeCompleted when speech_detected=true and skips when speech_detected=false", async () => {
    const onCompleted = vi.fn();
    mockPost
      .mockResolvedValueOnce({
        part: "PART_2",
        topic: "Env",
        overall_estimated_band: 0.0,
        heard_transcript: "",
        transcription_source: "STT_UNAVAILABLE",
        word_count: 0,
        speech_detected: false,
        criteria_scores: { fluency_coherence: 0, lexical_resource: 0, grammatical_range_accuracy: 0, pronunciation: "NOT_ASSESSED" },
      })
      .mockResolvedValueOnce({
        part: "PART_2",
        topic: "Env",
        overall_estimated_band: 6.5,
        heard_transcript: "Looking back, air pollution is a pressing issue in my city.",
        transcription_source: "TEXT_INPUT",
        word_count: 11,
        speech_detected: true,
        criteria_scores: { fluency_coherence: 6.5, lexical_resource: 6.5, grammatical_range_accuracy: 6.5, pronunciation: "NOT_ASSESSED" },
      });

    render(<SpeakingPracticeStudio onPracticeCompleted={onCompleted} />);
    fireEvent.click(screen.getByRole("button", { name: /Nhập văn bản/i }));
    const textarea = screen.getByPlaceholderText(/Ví dụ: Well, looking back/i);

    // 1. speech_detected=false -> must NOT trigger refresh callback
    fireEvent.change(textarea, { target: { value: "test" } });
    fireEvent.click(screen.getByRole("button", { name: /Gửi AI Chấm Bài Nói/i }));
    await waitFor(() => expect(screen.getByTestId("speaking-heard-transcript")).toBeTruthy());
    expect(onCompleted).not.toHaveBeenCalled();

    // 2. speech_detected=true -> invokes refresh callback
    fireEvent.change(textarea, { target: { value: "Looking back, air pollution is a pressing issue in my city." } });
    fireEvent.click(screen.getByRole("button", { name: /Gửi AI Chấm Bài Nói/i }));
    await waitFor(() => expect(onCompleted).toHaveBeenCalledTimes(1));
  });

  it("keeps Next.js Edge fallback Speaking schema aligned with FastAPI and removes A1/5.5 fabrication from data-service", () => {
    const routeSrc = fs.readFileSync(path.resolve(__dirname, "../app/api/v1/[...path]/route.ts"), "utf-8");
    for (const field of ["filler_words", "filler_count", "discourse_markers", "topic_relevance", "improved_sample", "NOT_ASSESSED"]) {
      expect(routeSrc).toContain(field);
    }

    const dsSrc = fs.readFileSync(path.resolve(__dirname, "../lib/data-service.ts"), "utf-8");
    expect(dsSrc).not.toContain('ev?.overall_band || 5.5');
    expect(dsSrc).not.toContain('classData?.code ? "A1" : ""');
  });
});

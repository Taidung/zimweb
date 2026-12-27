import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { SpeakingPracticeStudio } from "@/components/SpeakingPracticeStudio";
import { apiClient } from "@/lib/api-client";

vi.mock("@/lib/api-client", () => ({
  apiClient: {
    post: vi.fn(),
  },
}));

describe("SpeakingPracticeStudio", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("supports Part 1/2/3 switching, fluency pills, shadowing speed, attempt delta, and NOT_ASSESSED pronunciation", async () => {
    (apiClient.post as any)
      .mockResolvedValueOnce({
        part: "PART_3",
        topic: "Environmental Policies",
        overall_estimated_band: 6.0,
        heard_transcript: "Um, when I visit my hometown last year, air pollution was very good to notice.",
        transcription_source: "TEXT_INPUT",
        word_count: 16,
        speaking_duration_seconds: null,
        words_per_minute: null,
        pace_feedback: "",
        speech_detected: true,
        used_llm: true,
        filler_words: ["um"],
        filler_count: 1,
        discourse_markers: [],
        topic_relevance: "ON_TOPIC",
        criteria_scores: {
          fluency_coherence: 6.0,
          lexical_resource: 6.0,
          grammatical_range_accuracy: 5.5,
          pronunciation: "NOT_ASSESSED",
        },
        criteria_feedback: { pronunciation: "NOT_ASSESSED" },
        strengths: ["Trả lời đúng trọng tâm câu hỏi."],
        weaknesses: ["Cần sửa thì quá khứ đơn."],
        grammar_corrections: [
          {
            original: "When I visit",
            corrected: "When I visited",
            explanation: "Kể lại sự kiện năm ngoái dùng thì quá khứ đơn.",
          },
        ],
        vocabulary_upgrades: [
          {
            original: "very good",
            upgraded: "noticeable / significant",
            explanation: "Dùng tính từ chính xác ngữ cảnh hơn.",
          },
        ],
        improved_sample: "When I visited my hometown last year, air pollution had become a pressing issue.",
        follow_up_question: "What role should local schools play in raising environmental awareness?",
        fluency_notes: "Nên triển khai thêm ví dụ thực tế.",
        pronunciation_notice: "Pronunciation was NOT ASSESSED.",
        disclaimer: "AI_ESTIMATED",
      })
      .mockResolvedValueOnce({
        part: "PART_3",
        topic: "Environmental Policies",
        overall_estimated_band: 6.5,
        heard_transcript: "Looking back, environmental policies have improved air quality significantly.",
        transcription_source: "TEXT_INPUT",
        word_count: 22,
        speaking_duration_seconds: null,
        words_per_minute: null,
        pace_feedback: "",
        speech_detected: true,
        used_llm: false,
        filler_words: [],
        filler_count: 0,
        discourse_markers: ["looking back"],
        topic_relevance: "ON_TOPIC",
        criteria_scores: {
          fluency_coherence: 6.5,
          lexical_resource: 6.5,
          grammatical_range_accuracy: 6.5,
          pronunciation: "NOT_ASSESSED",
        },
        criteria_feedback: { pronunciation: "NOT_ASSESSED" },
        strengths: ["Ít từ đệm và dùng từ nối tốt."],
        weaknesses: [],
        grammar_corrections: [],
        vocabulary_upgrades: [],
        improved_sample: "From a broader perspective, environmental policies play an indispensable role.",
        follow_up_question: "How can citizens support green initiatives?",
        fluency_notes: "Mạch nói tự nhiên.",
        pronunciation_notice: "Pronunciation was NOT ASSESSED.",
        disclaimer: "AI_ESTIMATED",
      });

    render(<SpeakingPracticeStudio />);

    // Switch to Part 3
    fireEvent.click(screen.getByRole("button", { name: /Part 3/i }));
    expect(screen.getByText(/SPEAKING PART 3/i)).toBeTruthy();

    // Switch to text fallback mode
    fireEvent.click(screen.getByRole("button", { name: /Nhập văn bản/i }));
    const textarea = screen.getByPlaceholderText(/Ví dụ: Well, looking back/i);
    fireEvent.change(textarea, {
      target: { value: "Um, when I visit my hometown last year, air pollution was a problem." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Gửi AI Chấm Bài Nói/i }));

    await waitFor(() => {
      expect(screen.getByTestId("speaking-heard-transcript")).toBeTruthy();
    });

    expect(screen.getByTestId("speaking-fluency-pills").textContent).toContain("Từ đệm: 1 (um)");
    expect(screen.getAllByText(/When I visited/i).length).toBeGreaterThan(0);
    expect(screen.getByText(/noticeable \/ significant/i)).toBeTruthy();
    expect(screen.getAllByText(/NOT_ASSESSED/i).length).toBeGreaterThan(0);

    // Toggle shadowing speed 1.0x -> 0.85x
    const speedBtn = screen.getByRole("button", { name: /Tốc độ đọc bài mẫu/i });
    expect(speedBtn.textContent).toBe("1x");
    fireEvent.click(speedBtn);
    expect(speedBtn.textContent).toBe("0.85x");

    // Second attempt -> verifies attempt-over-attempt improvement delta
    fireEvent.change(textarea, {
      target: { value: "Looking back, environmental policies have improved air quality significantly." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Gửi AI Chấm Bài Nói/i }));

    await waitFor(() => {
      expect(screen.getByTestId("speaking-improvement-delta")).toBeTruthy();
    });
    expect(screen.getByTestId("speaking-improvement-delta").textContent).toContain("Band +0.5");
  });
});

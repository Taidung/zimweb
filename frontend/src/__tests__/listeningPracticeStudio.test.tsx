import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { ListeningPracticeStudio } from "@/components/ListeningPracticeStudio";
import { parseDialogueTurns } from "@/lib/listening-speech";
import { apiClient } from "@/lib/api-client";

vi.mock("@/lib/api-client", () => ({
  apiClient: {
    get: vi.fn(),
    post: vi.fn(),
  },
}));

const MOCK_SETS = [
  {
    id: "lis-set-sec1-housing",
    section: "Section 1",
    level: "Band 4.5–5.5",
    title: "Campus Accommodation",
    topic: "Accommodation",
    duration_minutes: 6,
    transcript:
      "Receptionist: Standard studios are 195 pounds per week.\nStudent: Where do I collect the key?",
    questions: [
      {
        id: "lis1-q1",
        question_type: "SHORT_ANSWER",
        prompt_text: "What is the weekly rent?",
      },
    ],
  },
  {
    id: "lis-set-sec2-campus-tour",
    section: "Section 2",
    level: "Band 5.0–6.0",
    title: "Campus Library Orientation",
    topic: "Orientation",
    duration_minutes: 6,
    transcript: "Coordinator: We extend weekday hours until 11 p.m.",
    questions: [],
  },
  {
    id: "lis-set-sec3-research",
    section: "Section 3",
    level: "Band 5.5–6.5",
    title: "Urban Stormwater Tutorial",
    topic: "Academic",
    duration_minutes: 7,
    transcript: "Maya: Our measurements showed a 35 percent surge.",
    questions: [],
  },
  {
    id: "lis-set-sec4-microplastics",
    section: "Section 4",
    level: "Band 6.5–7.5",
    title: "Coastal Microplastics",
    topic: "Marine Ecology",
    duration_minutes: 8,
    transcript: "Lecturer: Domestic laundry runoff accounts for 72 percent.",
    questions: [],
  },
];

describe("ListeningPracticeStudio & DialogueSpeechPlayer", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (apiClient.get as any).mockResolvedValue({ sets: MOCK_SETS });
  });

  it("parses dialogue turns and strips speaker prefixes for TTS", () => {
    const turns = parseDialogueTurns("Receptionist: Hello there.\nStudent: Hi!");
    expect(turns).toEqual([
      { speaker: "Receptionist", text: "Hello there." },
      { speaker: "Student", text: "Hi!" },
    ]);
  });

  it("renders all 4 Listening sections, enforces Exam Mode lock before submit, and reveals evidence + progress delta", async () => {
    const speakMock = vi.fn((utter: any) => {
      if (utter.onend) utter.onend();
    });
    const cancelMock = vi.fn();
    vi.stubGlobal("speechSynthesis", {
      speak: speakMock,
      cancel: cancelMock,
      pause: vi.fn(),
      resume: vi.fn(),
      getVoices: () => [{ lang: "en-GB", name: "UK English" }],
    });
    vi.stubGlobal("SpeechSynthesisUtterance", function (this: any, text: string) {
      this.text = text;
      this.lang = "en-GB";
      this.rate = 1;
      this.pitch = 1;
    } as any);

    (apiClient.post as any)
      .mockResolvedValueOnce({
        set_id: "lis-set-sec1-housing",
        title: "Campus Accommodation",
        score: 0,
        total: 1,
        accuracy_percent: 0,
        estimated_band: 4.0,
        provenance: "OBJECTIVE_KEY",
        trap_summary: ["Listening Distractor (Self-Correction)"],
        transcript: MOCK_SETS[0].transcript,
        results: [
          {
            question_id: "lis1-q1",
            user_answer: "185",
            correct_answer: "195",
            is_correct: false,
            mistake_type: "Listening Distractor (Self-Correction)",
            evidence_quote: "Standard studios are 195 pounds per week.",
            explanation: "Đính chính từ 185 sang 195.",
          },
        ],
      })
      .mockResolvedValueOnce({
        set_id: "lis-set-sec1-housing",
        title: "Campus Accommodation",
        score: 1,
        total: 1,
        accuracy_percent: 100,
        estimated_band: 7.5,
        provenance: "OBJECTIVE_KEY",
        trap_summary: [],
        transcript: MOCK_SETS[0].transcript,
        results: [
          {
            question_id: "lis1-q1",
            user_answer: "195",
            correct_answer: "195",
            is_correct: true,
            mistake_type: "Listening Distractor (Self-Correction)",
            evidence_quote: "Standard studios are 195 pounds per week.",
            explanation: "Đính chính từ 185 sang 195.",
          },
        ],
      });

    render(<ListeningPracticeStudio />);

    await waitFor(() => {
      expect(screen.getByRole("button", { name: /Section 1:/i })).toBeTruthy();
    });
    expect(screen.getByRole("button", { name: /Section 2:/i })).toBeTruthy();
    expect(screen.getByRole("button", { name: /Section 3:/i })).toBeTruthy();
    expect(screen.getByRole("button", { name: /Section 4:/i })).toBeTruthy();

    // Exam mode locks transcript before submission
    const transcriptLockBtn = screen.getByRole("button", { name: /Transcript khóa/i }) as HTMLButtonElement;
    expect(transcriptLockBtn.disabled).toBe(true);

    // Play audio -> speaks turn-by-turn without "Receptionist:" prefix
    fireEvent.click(screen.getByRole("button", { name: /Phát audio bài nghe/i }));
    expect(speakMock).toHaveBeenCalledTimes(2);
    expect(speakMock.mock.calls[0][0].text).toBe("Standard studios are 195 pounds per week.");

    // Submit first attempt (wrong answer)
    const input = screen.getByPlaceholderText(/Nhập đáp án ngắn/i);
    fireEvent.change(input, { target: { value: "185" } });
    fireEvent.click(screen.getByRole("button", { name: /Nộp & Chấm Điểm Listening/i }));

    await waitFor(() => {
      expect(screen.getByTestId("listening-transcript-box")).toBeTruthy();
    });
    expect(screen.getByText(/Listening Distractor \(Self-Correction\)/i)).toBeTruthy();

    // Submit second attempt (correct answer) -> shows progress delta
    fireEvent.change(input, { target: { value: "195" } });
    fireEvent.click(screen.getByRole("button", { name: /Nộp & Chấm Điểm Listening/i }));

    await waitFor(() => {
      expect(screen.getByTestId("listening-progress-delta")).toBeTruthy();
    });
    expect(screen.getByTestId("listening-progress-delta").textContent).toContain("+1 câu");

    vi.unstubAllGlobals();
  });
});

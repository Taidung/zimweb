import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { WritingPracticeStudio } from "@/components/WritingPracticeStudio";
import { apiClient } from "@/lib/api-client";

vi.mock("@/lib/api-client", () => ({
  apiClient: {
    post: vi.fn(),
  },
}));

describe("WritingPracticeStudio", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  it("supports Task 1/Task 2 switching and renders rich AI rubric evaluation", async () => {
    (apiClient.post as any).mockResolvedValue({
      task_type: "TASK_1_ACADEMIC",
      overall_estimated_band: 6.5,
      word_count: 162,
      paragraph_count: 3,
      criteria_scores: {
        task_response: 6.5,
        coherence_cohesion: 6.5,
        lexical_resource: 6.5,
        grammatical_range_accuracy: 6.5,
      },
      criteria_feedback: {
        task_response: "Đạt chuẩn độ dài và mô tả được xu hướng chính.",
        coherence_cohesion: "Bố cục 3 đoạn rõ ràng.",
        lexical_resource: "Từ vựng mô tả số liệu phù hợp.",
        grammatical_range_accuracy: "Có sử dụng câu phức.",
      },
      strengths: ["Có đoạn Overview rõ ràng."],
      weaknesses: ["Cần thêm so sánh số liệu cụ thể hơn."],
      sample_corrections: [
        {
          original: "solar power grow fast",
          correction: "solar power grew rapidly",
          explanation: "Dùng thì quá khứ đơn cho số liệu năm 2010.",
        },
      ],
      vocabulary_upgrades: [
        {
          original: "grow fast",
          upgraded: "experience a sharp surge",
          explanation: "Diễn đạt xu hướng tăng mạnh học thuật hơn.",
        },
      ],
      improved_paragraph: "Overall, solar power experienced a sharp surge across all surveyed nations.",
      next_step_prompt: "Bổ sung số liệu phần trăm cụ thể cho năm 2025.",
      recommended_focus_areas: ["Lexical Resource"],
      used_llm: true,
    });

    const onNotify = vi.fn();
    render(<WritingPracticeStudio onNotify={onNotify} />);

    // Default Task 2 target is 250 words
    expect(screen.getByTestId("writing-word-count").textContent).toContain("/ 250");

    // Switch to Task 1 Academic -> target updates to 150 words
    fireEvent.click(screen.getByRole("button", { name: /Task 1 — Academic/i }));
    expect(screen.getByTestId("writing-word-count").textContent).toContain("/ 150");

    const textarea = screen.getByPlaceholderText(/Nhập bài viết Task 1/i);
    fireEvent.change(textarea, {
      target: { value: "Overall, solar power grow fast between 2000 and 2025 in all four countries." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Gửi Bài Cho AI Thẩm Định/i }));

    await waitFor(() => {
      expect(screen.getByTestId("writing-evaluation-result")).toBeTruthy();
    });

    expect(screen.getByText(/Band 6\.5/i)).toBeTruthy();
    expect(screen.getByText(/solar power grew rapidly/i)).toBeTruthy();
    expect(screen.getByText(/experience a sharp surge/i)).toBeTruthy();
    expect(screen.getByText(/Overall, solar power experienced a sharp surge/i)).toBeTruthy();
    expect(onNotify).toHaveBeenCalledWith(expect.objectContaining({ type: "success" }));
  });

  it("shows explicit error alert and never fakes success when API rejects", async () => {
    (apiClient.post as any).mockRejectedValue(
      new Error("COURSE_ACTIVATION_REQUIRED: Vui lòng kích hoạt khóa học để sử dụng Phòng học AI.")
    );
    const onNotify = vi.fn();
    render(<WritingPracticeStudio onNotify={onNotify} />);

    const textarea = screen.getByPlaceholderText(/Nhập bài viết Task 2/i);
    fireEvent.change(textarea, {
      target: { value: "Online education has many advantages and disadvantages for modern university students." },
    });
    fireEvent.click(screen.getByRole("button", { name: /Gửi Bài Cho AI Thẩm Định/i }));

    await waitFor(() => {
      expect(screen.getByTestId("writing-error-alert")).toBeTruthy();
    });

    expect(screen.queryByTestId("writing-evaluation-result")).toBeNull();
    expect(screen.getByText(/COURSE_ACTIVATION_REQUIRED/i)).toBeTruthy();
    expect(onNotify).toHaveBeenCalledWith(expect.objectContaining({ type: "error" }));
  });
});

import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor, act } from "@testing-library/react";

vi.mock("@/lib/supabase", () => ({
  getSupabase: () => ({
    auth: {
      onAuthStateChange: () => ({ data: { subscription: { unsubscribe: vi.fn() } } }),
    },
  }),
}));

const mockPost = vi.fn();
vi.mock("@/lib/api-client", () => ({
  apiClient: { post: (...args: any[]) => mockPost(...args) },
  ApiError: class ApiError extends Error {
    status: number;
    data: any;
    constructor(status: number, message: string, data?: any) {
      super(message);
      this.status = status;
      this.data = data;
    }
  },
}));

import AIConsultationModal from "@/components/AIConsultationModal";
import { PortalAgentLauncher } from "@/components/PortalAgentLauncher";

describe("1 UI Chatbot & 3 Portal Agents Modal Behavior", () => {
  beforeEach(() => {
    sessionStorage.clear();
    vi.clearAllMocks();
    Element.prototype.scrollIntoView = vi.fn();
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue({ ok: true }));
  });

  it("routes 1 UI Chatbot (admission_agent) to /api/v1/consultation/chat and 3 Portal Agents to /api/v1/agents/execute", async () => {
    mockPost.mockResolvedValue({
      reply: "Phản hồi xác thực từ AI.",
      status: "ANSWERED",
      conversation_id: "conv-test-1",
    });

    // 1. UI Chatbot (admission_agent)
    const { rerender } = render(
      <AIConsultationModal isOpen={true} onClose={vi.fn()} agentId="admission_agent" />
    );
    const input = screen.getByPlaceholderText(/Hỏi về khóa học IELTS/i);
    fireEvent.change(input, { target: { value: "tham khảo giá" } });
    fireEvent.click(screen.getByRole("button", { name: "Gửi câu hỏi" }));
    await waitFor(() => expect(mockPost).toHaveBeenCalledTimes(1));
    expect(mockPost.mock.calls[0][0]).toBe("/api/v1/consultation/chat");

    // 2. Student Portal Agent (ielts_tutor_agent)
    rerender(<AIConsultationModal isOpen={true} onClose={vi.fn()} agentId="ielts_tutor_agent" />);
    const stuInput = screen.getByPlaceholderText(/Hỏi bài học trong khóa/i);
    fireEvent.change(stuInput, { target: { value: "hướng dẫn speaking part 2" } });
    fireEvent.click(screen.getByRole("button", { name: "Gửi câu hỏi" }));
    await waitFor(() => expect(mockPost).toHaveBeenCalledTimes(2));
    expect(mockPost.mock.calls[1][0]).toBe("/api/v1/agents/execute");
    expect(mockPost.mock.calls[1][1].agent_id).toBe("ielts_tutor_agent");

    // 3. Teacher Portal Agent (teacher_assistant_agent)
    rerender(<AIConsultationModal isOpen={true} onClose={vi.fn()} agentId="teacher_assistant_agent" />);
    const tchInput = screen.getByPlaceholderText(/Yêu cầu soạn giáo án/i);
    fireEvent.change(tchInput, { target: { value: "soạn giáo án 120 phút" } });
    fireEvent.click(screen.getByRole("button", { name: "Gửi câu hỏi" }));
    await waitFor(() => expect(mockPost).toHaveBeenCalledTimes(3));
    expect(mockPost.mock.calls[2][0]).toBe("/api/v1/agents/execute");
    expect(mockPost.mock.calls[2][1].agent_id).toBe("teacher_assistant_agent");

    // 4. Admin Portal Agent (admin_assistant_agent)
    rerender(<AIConsultationModal isOpen={true} onClose={vi.fn()} agentId="admin_assistant_agent" />);
    const admInput = screen.getByPlaceholderText(/Hỏi về KPI vận hành/i);
    fireEvent.change(admInput, { target: { value: "tóm tắt vận hành" } });
    fireEvent.click(screen.getByRole("button", { name: "Gửi câu hỏi" }));
    await waitFor(() => expect(mockPost).toHaveBeenCalledTimes(4));
    expect(mockPost.mock.calls[3][0]).toBe("/api/v1/agents/execute");
    expect(mockPost.mock.calls[3][1].agent_id).toBe("admin_assistant_agent");
  });

  it("opens PortalAgentLauncher with prefillMessage when zim:open-portal-agent event fires", async () => {
    render(
      <PortalAgentLauncher
        agents={[
          { agentId: "ielts_tutor_agent", label: "Gia sư IELTS AI" },
          { agentId: "learning_coach_agent", label: "Cố vấn Lộ trình AI" },
        ]}
      />
    );

    act(() => {
      window.dispatchEvent(
        new CustomEvent("zim:open-portal-agent", {
          detail: {
            agentId: "ielts_tutor_agent",
            prefillMessage: "Giải thích câu Listening Section 1 giúp em",
          },
        })
      );
    });

    await waitFor(() => {
      expect(screen.getByRole("dialog")).toBeTruthy();
      const input = screen.getByPlaceholderText(/Hỏi bài học trong khóa/i) as HTMLInputElement;
      expect(input.value).toBe("Giải thích câu Listening Section 1 giúp em");
    });
  });
});

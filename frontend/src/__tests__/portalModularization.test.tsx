import React from "react";
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { DegradedPersistenceBanner } from "@/features/portals/DegradedPersistenceBanner";
import { AdminClassCapacityCard } from "@/features/admin/AdminClassCapacityCard";
import { TeacherQuadrantSummary } from "@/features/teacher/TeacherQuadrantSummary";
import { StudentSkillProgressGrid } from "@/features/student/StudentSkillProgressGrid";

describe("TSK-120D Modular Portal Components", () => {
  it("DegradedPersistenceBanner hides when healthy and alerts on 503", () => {
    const { container } = render(<DegradedPersistenceBanner visible={false} />);
    expect(container.firstChild).toBeNull();

    const onRetry = vi.fn();
    render(<DegradedPersistenceBanner visible={true} onRetry={onRetry} />);
    expect(screen.getByRole("alert")).toHaveTextContent("503");
    fireEvent.click(screen.getByRole("button", { name: "Thử lại" }));
    expect(onRetry).toHaveBeenCalledTimes(1);
  });

  it("AdminClassCapacityCard renders 4-skill capacity with Vietnamese status", () => {
    const onView = vi.fn();
    render(
      <AdminClassCapacityCard
        cls={{
          id: "cls-1",
          code: "IELTS-5565-A",
          name: "IELTS 5.5–6.5 — Section A",
          enrolled_count: 8,
          max_students: 8,
          skills_taught: ["Listening", "Reading", "Writing", "Speaking"],
        }}
        onViewRoster={onView}
      />
    );
    expect(screen.getByText("Đã đủ sĩ số (8/8)")).toBeInTheDocument();
    expect(screen.getByText("8 / 8 học viên (100%)")).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: "Xem danh sách lớp" }));
    expect(onView).toHaveBeenCalledWith("cls-1");
  });

  it("TeacherQuadrantSummary renders 4 pedagogical quadrants", () => {
    render(
      <TeacherQuadrantSummary
        items={[
          { label: "Tiến độ vượt bậc", count: 2, highlightStudent: "Nguyễn Minh Anh", note: "Đạt mục tiêu tuần", tone: "emerald" },
        ]}
      />
    );
    expect(screen.getByText("Tiến độ vượt bậc (2)")).toBeInTheDocument();
    expect(screen.getByText("Nguyễn Minh Anh")).toBeInTheDocument();
  });

  it("StudentSkillProgressGrid displays band scores and handles unassessed skills honestly", () => {
    render(
      <StudentSkillProgressGrid
        skills={[
          { skill: "Listening", currentBand: 6.0, entryBand: 5.5 },
          { skill: "Speaking", currentBand: null, entryBand: null, provenanceNote: "Chưa ghi âm" },
        ]}
      />
    );
    expect(screen.getByText("Band 6.0")).toBeInTheDocument();
    expect(screen.getByText("+0.5")).toBeInTheDocument();
    expect(screen.getByText("Chưa đánh giá")).toBeInTheDocument();
  });
});

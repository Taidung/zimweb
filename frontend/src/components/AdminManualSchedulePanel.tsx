"use client";

import React, { useEffect, useState } from "react";
import { CheckCircle2, Calendar, Users, ArrowRightLeft, AlertCircle } from "lucide-react";
import { transferStudentClass } from "@/lib/data-service";

export function AdminManualSchedulePanel({
  students = [],
  classes = [],
  onTransferred,
}: {
  students?: any[];
  classes?: any[];
  onTransferred?: () => void;
}) {
  const [selectedStudentId, setSelectedStudentId] = useState("");
  const [selectedClassId, setSelectedClassId] = useState("");
  const [note, setNote] = useState("");
  const [submitting, setSubmitting] = useState(false);
  const [submittedInfo, setSubmittedInfo] = useState<string | null>(null);
  const [errorInfo, setErrorInfo] = useState<string | null>(null);

  useEffect(() => {
    if (!selectedStudentId && students.length > 0) {
      setSelectedStudentId(String(students[0].id || ""));
    }
  }, [students, selectedStudentId]);

  useEffect(() => {
    if (!selectedClassId && classes.length > 0) {
      const openCls = classes.find((c) => Number(c.enrolled_count ?? 0) < Number(c.max_students ?? 8)) || classes[0];
      setSelectedClassId(String(openCls.id || openCls.code || ""));
    }
  }, [classes, selectedClassId]);

  const handleAssignClass = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedStudentId || !selectedClassId) {
      setErrorInfo("Vui lòng chọn đầy đủ học viên và lớp mục tiêu.");
      return;
    }
    setSubmitting(true);
    setErrorInfo(null);
    setSubmittedInfo(null);
    try {
      const res = await transferStudentClass(
        selectedStudentId,
        selectedClassId,
        note.trim() || "Admin xếp lớp thủ công từ bảng Thời khóa biểu"
      );
      const st = students.find((s) => String(s.id) === selectedStudentId);
      const cls = classes.find((c) => String(c.id || c.code) === selectedClassId);
      setSubmittedInfo(
        `Đã xếp học viên ${st?.name || selectedStudentId} vào lớp ${cls?.code || selectedClassId} trên Supabase Cloud (${res?.status || "ENROLLED"}).`
      );
      setNote("");
      onTransferred?.();
    } catch (err: any) {
      setErrorInfo(err?.message || "Không thể chuyển/xếp lớp lúc này. Vui lòng kiểm tra sĩ số trần 8/8 hoặc thử lại.");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="rounded-2xl border border-[#DA1E39]/30 bg-surface-elevated p-5 sm:p-6 shadow-sm space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-edge pb-3">
        <div>
          <h3 className="text-sm sm:text-base font-bold text-ink flex items-center gap-2">
            <ArrowRightLeft className="w-4 h-4 text-[#FF2E6D]" />
            Xếp Lớp &amp; Chuyển Ca Học Trực Tiếp (Dữ Liệu Thực)
          </h3>
          <p className="text-xs text-ink-secondary mt-0.5">
            Ghi nhận xếp lớp hoặc chuyển ca học trực tiếp vào Supabase với kiểm tra sĩ số trần 8/8 học viên. (Mã kích hoạt chỉ được cấp sau khi đối soát PAID trong mục Thanh toán QR.)
          </p>
        </div>
      </div>

      {students.length === 0 || classes.length === 0 ? (
        <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs text-ink-secondary">
          Đang chờ tải danh sách học viên và lớp học thực tế từ cơ sở dữ liệu Supabase...
        </div>
      ) : (
        <form onSubmit={handleAssignClass} className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <div>
            <label className="block text-xs font-semibold text-ink mb-1">Chọn học viên</label>
            <select
              value={selectedStudentId}
              onChange={(e) => setSelectedStudentId(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-input border border-edge-strong text-xs text-ink focus:outline-none focus:ring-2 focus:ring-[#FF2E6D]"
            >
              {students.map((st) => (
                <option key={st.id} value={st.id}>
                  {st.name} ({(st.classCode !== "UNASSIGNED" && st.classCode) || st.class_code || st.assigned_class || "Chưa xếp lớp"})
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-ink mb-1">Chọn lớp mục tiêu (trần 8 HV/lớp)</label>
            <select
              value={selectedClassId}
              onChange={(e) => setSelectedClassId(e.target.value)}
              className="w-full px-3 py-2 rounded-xl bg-input border border-edge-strong text-xs text-ink focus:outline-none focus:ring-2 focus:ring-[#FF2E6D]"
            >
              {classes.map((c) => {
                const enrolled = Number(c.enrolled_count ?? 0);
                const maxCap = Number(c.max_students ?? 8);
                return (
                  <option key={c.id || c.code} value={c.id || c.code}>
                    {c.code} — {c.name} ({enrolled}/{maxCap} HV)
                  </option>
                );
              })}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-ink mb-1">Lý do kiểm toán xếp/chuyển lớp</label>
            <input
              type="text"
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="Ví dụ: Điều chỉnh ca tối 3-5-7 theo nguyện vọng học viên"
              className="w-full px-3 py-2 rounded-xl bg-input border border-edge-strong text-xs text-ink focus:outline-none focus:ring-2 focus:ring-[#FF2E6D]"
            />
          </div>

          <div className="md:col-span-3 flex flex-wrap items-center justify-between gap-3 pt-1">
            <div className="flex flex-wrap items-center gap-3 text-[11px] text-ink-secondary">
              <span className="inline-flex items-center gap-1"><Calendar className="w-3.5 h-3.5 text-[#FF2E6D]" /> Đủ 4 kỹ năng (Rule 3.7)</span>
              <span className="inline-flex items-center gap-1"><Users className="w-3.5 h-3.5 text-[#FF2E6D]" /> Kiểm soát trần 8 HV/lớp</span>
            </div>
            <button
              type="submit"
              disabled={submitting}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-[#DA1E39] to-[#FF2E6D] hover:from-[#B91730] hover:to-[#E11D58] text-white text-xs font-bold shadow-md transition-all disabled:opacity-50"
            >
              <ArrowRightLeft className="w-3.5 h-3.5" />
              {submitting ? "Đang lưu Supabase..." : "Xác Nhận Xếp / Chuyển Lớp"}
            </button>
          </div>
        </form>
      )}

      {errorInfo && (
        <div className="p-3.5 rounded-xl bg-rose-500/10 border border-rose-500/30 text-xs text-rose-700 dark:text-rose-300 flex items-start gap-2.5">
          <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
          <p className="font-semibold">{errorInfo}</p>
        </div>
      )}

      {submittedInfo && (
        <div className="p-3.5 rounded-xl bg-emerald-500/10 border border-emerald-500/30 text-xs text-emerald-700 dark:text-emerald-300 flex items-start gap-2.5">
          <CheckCircle2 className="w-4 h-4 shrink-0 mt-0.5" />
          <p className="font-semibold">{submittedInfo}</p>
        </div>
      )}
    </div>
  );
}

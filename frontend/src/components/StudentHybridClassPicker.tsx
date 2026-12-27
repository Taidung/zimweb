"use client";

import React, { useState } from "react";
import { Calendar, CheckCircle2, KeyRound, Users, Sparkles } from "lucide-react";

const HYBRID_OPEN_OPTIONS = [
  { code: "IELTS-5565-C1", title: "Lựa chọn 1: Tối Thứ 2 • 4 • 6", time: "19:00 – 21:00", teacher: "Thầy Trần Gia Huy", seatsLeft: 5 },
  { code: "IELTS-5565-C2", title: "Lựa chọn 2: Tối Thứ 3 • 5 • 7", time: "19:00 – 21:00", teacher: "Cô Nguyễn Thu Trang", seatsLeft: 6 },
  { code: "IELTS-5565-C3", title: "Lựa chọn 3: Sáng Thứ 7 • Chủ Nhật", time: "09:00 – 12:00", teacher: "Thầy Trần Gia Huy", seatsLeft: 8 },
];

export function StudentHybridClassPicker() {
  const [selectedCode, setSelectedCode] = useState(HYBRID_OPEN_OPTIONS[0].code);
  const [preferenceSent, setPreferenceSent] = useState(false);
  const [activationCode, setActivationCode] = useState("");
  const [activatedMsg, setActivatedMsg] = useState<string | null>(null);

  const handleActivate = (e: React.FormEvent) => {
    e.preventDefault();
    const cleaned = activationCode.trim().toUpperCase();
    if (!cleaned.startsWith("ZIM-ACT-") || cleaned.length < 12) {
      setActivatedMsg("Mã kích hoạt chưa đúng định dạng (ví dụ: ZIM-ACT-XXXXXX do Admin cấp qua email sau khi xác nhận thanh toán).");
      return;
    }
    setActivatedMsg(`Kích hoạt thành công với mã ${cleaned}! Lớp học 4 kỹ năng (${selectedCode}) đã sẵn sàng.`);
  };

  return (
    <div className="rounded-2xl border border-[#DA1E39]/30 bg-surface-elevated p-5 sm:p-6 shadow-sm space-y-5">
      <div>
        <h3 className="text-sm sm:text-base font-bold text-ink flex items-center gap-2">
          <Sparkles className="w-4 h-4 text-[#FF2E6D]" />
          Chọn Lịch Học Gói Hybrid (3 Lớp Đang Trống) &amp; Kích Hoạt Khóa Học
        </h3>
        <p className="text-xs text-ink-secondary mt-0.5">
          Chọn 1 trong 3 khung giờ đang còn chỗ trống (đủ 4 kỹ năng • tối đa 8 HV/lớp). Sau khi thanh toán được xác nhận, nhập mã kích hoạt nhận qua Gmail.
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
        {HYBRID_OPEN_OPTIONS.map((opt) => {
          const active = selectedCode === opt.code;
          return (
            <button
              key={opt.code}
              type="button"
              onClick={() => {
                setSelectedCode(opt.code);
                setPreferenceSent(false);
              }}
              className={`text-left p-4 rounded-xl border transition-all space-y-1.5 ${
                active
                  ? "border-[#FF2E6D] bg-[#DA1E39]/10 ring-1 ring-[#FF2E6D]"
                  : "border-edge bg-surface hover:border-[#DA1E39]/50"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-xs font-bold text-ink">{opt.title}</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-[#DA1E39]/15 text-[#FF2E6D] font-bold">
                  Còn {opt.seatsLeft}/8 chỗ
                </span>
              </div>
              <p className="text-xs text-ink-secondary flex items-center gap-1.5">
                <Calendar className="w-3.5 h-3.5 text-[#FF2E6D]" /> {opt.time}
              </p>
              <p className="text-[11px] text-ink-muted flex items-center gap-1.5">
                <Users className="w-3.5 h-3.5" /> {opt.teacher} • {opt.code}
              </p>
            </button>
          );
        })}
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 pt-1">
        <button
          type="button"
          onClick={() => setPreferenceSent(true)}
          className="px-4 py-2 rounded-xl bg-gradient-to-r from-[#DA1E39] to-[#FF2E6D] text-white text-xs font-bold shadow-sm hover:opacity-95 transition-opacity"
        >
          Gửi Nguyện Vọng Xếp Lớp ({selectedCode}) Cho Admin
        </button>
        {preferenceSent && (
          <span className="text-xs font-semibold text-emerald-600 dark:text-emerald-400 flex items-center gap-1.5">
            <CheckCircle2 className="w-4 h-4" /> Đã gửi nguyện vọng lớp {selectedCode} — chờ Admin xác nhận &amp; gửi mã qua Gmail!
          </span>
        )}
      </div>

      <form onSubmit={handleActivate} className="pt-3 border-t border-edge flex flex-col sm:flex-row gap-2">
        <div className="relative flex-1">
          <KeyRound className="w-4 h-4 text-[#FF2E6D] absolute left-3 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={activationCode}
            onChange={(e) => setActivationCode(e.target.value)}
            placeholder="Nhập mã kích hoạt từ email (ví dụ: ZIM-ACT-8K2P9Q)"
            className="w-full pl-9 pr-3 py-2 rounded-xl bg-input border border-edge-strong text-xs text-ink font-mono focus:outline-none focus:ring-2 focus:ring-[#FF2E6D]"
          />
        </div>
        <button
          type="submit"
          className="px-4 py-2 rounded-xl bg-slate-900 dark:bg-[#DA1E39] text-white text-xs font-bold hover:opacity-90 transition-opacity"
        >
          Kích Hoạt Khóa Học
        </button>
      </form>

      {activatedMsg && (
        <p className="text-xs font-semibold text-[#FF2E6D]">{activatedMsg}</p>
      )}
    </div>
  );
}

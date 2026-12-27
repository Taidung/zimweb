"use client";

import React from "react";
import Link from "next/link";
import { X, ArrowRight, Gift, Award } from "lucide-react";
import { useGuestConversion } from "@/context/GuestConversionContext";

export default function GuestVoucherPopup() {
  const { isPopupVisible, activeBranch, claimSessionToken, dismissPromotion } = useGuestConversion();

  if (!isPopupVisible || !activeBranch) {
    return null;
  }

  const isPlacementBranch = activeBranch === "PLACEMENT";
  const registerHref =
    isPlacementBranch && claimSessionToken
      ? `/auth/register?claim_token=${encodeURIComponent(claimSessionToken)}`
      : "/auth/register";

  return (
    <aside
      role="dialog"
      aria-modal="false"
      aria-labelledby="zim-guest-voucher-title"
      data-testid="guest-voucher-popup"
      data-branch={activeBranch}
      className="fixed bottom-4 left-4 right-4 sm:right-auto sm:left-6 sm:bottom-6 z-40 sm:w-[390px] max-w-[calc(100vw-2rem)] rounded-2xl bg-white dark:bg-[#162033] border border-slate-200 dark:border-slate-700/80 shadow-xl shadow-slate-900/10 dark:shadow-black/40 p-5 sm:p-6 animate-in fade-in slide-in-from-bottom-4 duration-200"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <div className="w-9 h-9 rounded-xl bg-blue-50 dark:bg-blue-950/60 border border-blue-200/70 dark:border-blue-800/70 text-brand-700 dark:text-blue-400 flex items-center justify-center shrink-0">
            {isPlacementBranch ? <Award className="w-4 h-4" /> : <Gift className="w-4 h-4" />}
          </div>
          <span className="text-[11px] font-bold uppercase tracking-wider text-brand-700 dark:text-blue-400">
            {isPlacementBranch ? "Hoàn tất đánh giá" : "Ưu đãi thành viên mới"}
          </span>
        </div>

        <button
          type="button"
          onClick={dismissPromotion}
          aria-label="Đóng thông báo ưu đãi"
          data-testid="guest-voucher-close"
          className="p-1.5 rounded-lg text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition-colors cursor-pointer shrink-0"
        >
          <X className="w-4 h-4" />
        </button>
      </div>

      <div className="mt-3.5 space-y-2">
        <h3
          id="zim-guest-voucher-title"
          className="text-base sm:text-lg font-bold text-slate-900 dark:text-slate-100 leading-snug"
        >
          {isPlacementBranch
            ? "Lộ trình IELTS của bạn đã sẵn sàng!"
            : "Một khởi đầu tốt cho hành trình IELTS của bạn"}
        </h3>

        <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
          {isPlacementBranch
            ? "Đăng ký tài khoản để lưu kết quả đánh giá, theo dõi tiến độ và nhận ưu đãi 10% dành cho thành viên mới."
            : "Đăng ký tài khoản ZIM để nhận ưu đãi 10% dành cho thành viên mới và bắt đầu lộ trình học tập cá nhân hóa."}
        </p>
      </div>

      <div className="mt-4 pt-3.5 border-t border-slate-100 dark:border-slate-800 space-y-2.5">
        <Link
          href={registerHref}
          data-testid="guest-voucher-cta"
          className="w-full inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl text-xs sm:text-sm font-bold text-white bg-gradient-to-r from-[#DA1E39] to-[#FF2E6D] hover:from-[#B8142C] hover:to-[#E01B5A] transition-all shadow-md shadow-[#DA1E39]/25"
        >
          <span>{isPlacementBranch ? "Đăng ký và lưu kết quả" : "Đăng ký nhận ưu đãi"}</span>
          <ArrowRight className="w-4 h-4" />
        </Link>

        <p className="text-[11px] text-slate-500 dark:text-slate-400 text-center">
          Ưu đãi áp dụng theo điều kiện chương trình.
        </p>
      </div>
    </aside>
  );
}

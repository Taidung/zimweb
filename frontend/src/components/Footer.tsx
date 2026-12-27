"use client";

import React from "react";
import Link from "next/link";
import { ArrowUp } from "lucide-react";
import { ThemeToggle } from "@/components/ThemeToggle";
import { useAuth } from "@/context/AuthContext";

export default function Footer() {
  const { user } = useAuth();

  const scrollToTop = () => {
    if (typeof window !== "undefined") {
      window.scrollTo({ top: 0, behavior: "smooth" });
    }
  };

  const roleWorkspace =
    user?.role === "admin"
      ? { label: "Quản trị vận hành", href: "/portal/admin" }
      : user?.role === "teacher"
      ? { label: "Không gian giảng viên", href: "/portal/teacher" }
      : user?.role === "student"
      ? { label: "Không gian học viên", href: "/portal/student" }
      : null;

  return (
    <footer className="bg-footer text-white/80 text-xs border-t border-footer-edge">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12 lg:py-16">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-8 mb-12">
          {/* Brand Column */}
          <div className="lg:col-span-2 space-y-4">
            <Link
              href="/"
              className="zim-action inline-flex items-center space-x-2.5 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
            >
              <div className="w-9 h-9 rounded-lg bg-gradient-to-br from-[#2563EB] to-[#1D4ED8] text-white flex items-center justify-center font-extrabold text-base shadow-sm">
                Z
              </div>
              <span className="font-bold text-base sm:text-lg text-white tracking-tight">
                ZIM <span className="font-semibold text-xs sm:text-sm tracking-[0.06em] text-white/80">ACADEMIC</span>
              </span>
            </Link>
            <p className="text-white/80 text-xs sm:text-sm leading-relaxed max-w-sm">
              Hệ thống đào tạo IELTS học thuật theo năng lực thực tế: giảng viên trực tiếp giảng dạy, biên soạn giáo án và chấm chữa chính thức; môi trường tự luyện bổ trợ đối chiếu nguồn học liệu.
            </p>
            <div className="flex flex-wrap items-center gap-3 pt-1">
              <ThemeToggle showLabels />
            </div>
          </div>

          {/* Courses Column */}
          <div className="space-y-3">
            <h4 className="text-xs font-semibold text-white tracking-wide">Chương trình đào tạo</h4>
            <ul className="space-y-2 text-white/80">
              <li>
                <Link href="/courses" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  Danh mục 6 cấp độ khóa học
                </Link>
              </li>
              <li>
                <Link href="/courses/ielts-foundation-35" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  IELTS Foundation (<span className="zim-num">0–3.5</span>)
                </Link>
              </li>
              <li>
                <Link href="/courses/ielts-intermediate-55" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  IELTS Intermediate (<span className="zim-num">4.5–5.5</span>)
                </Link>
              </li>
              <li>
                <Link href="/courses/ielts-upper-intermediate-65" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  IELTS Upper-Intermediate (<span className="zim-num">5.5–6.5</span>)
                </Link>
              </li>
              <li>
                <Link href="/courses/ielts-master-75" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  IELTS Master (<span className="zim-num">7.0–7.5+</span>)
                </Link>
              </li>
            </ul>
          </div>

          {/* Learning Method & Curriculum Column */}
          <div className="space-y-3">
            <h4 className="text-xs font-semibold text-white tracking-wide">Học thuật & Lộ trình</h4>
            <ul className="space-y-2 text-white/80">
              <li>
                <Link href="/lessons" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  Lộ trình 4 kỹ năng IELTS
                </Link>
              </li>
              <li>
                <Link href="/resources" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  Thư viện học liệu tham chiếu
                </Link>
              </li>
              <li>
                <Link href="/learning-method" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  Phương pháp AI + Giảng viên
                </Link>
              </li>
              <li>
                <Link href="/#giang-vien" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  Chuẩn mực đội ngũ giảng viên
                </Link>
              </li>
              <li>
                <Link href="/#faq" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  Câu hỏi thường gặp
                </Link>
              </li>
            </ul>
          </div>

          {/* Assessment & Account */}
          <div className="space-y-3">
            <h4 className="text-xs font-semibold text-white tracking-wide">Bắt đầu học tập</h4>
            <ul className="space-y-2 text-white/80">
              <li>
                <Link href="/placement" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                  Test đầu vào miễn phí (<span className="zim-num">30</span> phút)
                </Link>
              </li>
              {roleWorkspace ? (
                <li>
                  <Link href={roleWorkspace.href} className="zim-action hover:text-white font-semibold text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                    {roleWorkspace.label}
                  </Link>
                </li>
              ) : (
                <>
                  <li>
                    <Link href="/auth/login" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                      Đăng nhập tài khoản
                    </Link>
                  </li>
                  <li>
                    <Link href="/auth/register" className="zim-action hover:text-white focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand">
                      Tạo tài khoản học viên
                    </Link>
                  </li>
                </>
              )}
            </ul>
          </div>
        </div>

        {/* Bottom Copyright Bar */}
        <div className="pt-8 border-t border-footer-edge flex flex-col sm:flex-row items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-5 text-xs text-white/70">
            <span>© <span className="zim-num">{new Date().getFullYear()}</span> ZIM WEB. All rights reserved.</span>
            <span>Đào tạo IELTS Học thuật • Phân định minh bạch vai trò Giảng viên & Tự luyện</span>
          </div>

          <button
            type="button"
            onClick={scrollToTop}
            className="zim-action flex items-center gap-1.5 text-xs text-white/80 hover:text-white cursor-pointer py-1.5 px-2.5 rounded-md hover:bg-white/10 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.98]"
          >
            <span>Về đầu trang</span>
            <ArrowUp className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </footer>
  );
}

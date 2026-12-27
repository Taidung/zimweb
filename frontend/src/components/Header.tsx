"use client";

import React, { useState, useEffect, useRef } from "react";
import { createPortal } from "react-dom";
import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useAuth, UserRole } from "@/context/AuthContext";
import { ThemeToggle } from "@/components/ThemeToggle";
import ActionButton from "@/components/ui/ActionButton";
import {
  Menu,
  X,
  ArrowRight,
  GraduationCap,
  Users,
  BookOpen,
  Layers,
  LogIn,
  LogOut,
  Compass,
  Settings,
  ClipboardCheck,
  MessageSquareText,
  Home,
  ChevronDown,
  Search,
  Info,
} from "lucide-react";

interface HeaderProps {
  onOpenConsultation?: () => void;
}

interface DropdownItem {
  label: string;
  desc: string;
  href: string;
}

const NAV_DROPDOWNS: Record<string, DropdownItem[]> = {
  "/courses": [
    { label: "Tất cả khóa học IELTS", desc: "Danh mục 6 cấp độ chuẩn học thuật", href: "/courses" },
    { label: "Foundation (0 – 3.5)", desc: "Xây nền tảng ngữ pháp & phát âm", href: "/courses/ielts-foundation-35" },
    { label: "Pre-Intermediate (3.5 – 4.5)", desc: "Làm quen 4 kỹ năng IELTS", href: "/courses/ielts-pre-intermediate-45" },
    { label: "Intermediate (4.5 – 5.5)", desc: "Phát triển chiến thuật làm bài", href: "/courses/ielts-intermediate-55" },
    { label: "Upper-Intermediate (5.5 – 6.5)", desc: "Cấp độ đề xuất — bứt phá 6.5+", href: "/courses/ielts-upper-intermediate-65" },
    { label: "Advanced & Master (6.5 – 7.5+)", desc: "Chuyên sâu học thuật band cao", href: "/courses/ielts-advanced-70" },
  ],
  "/lessons": [
    { label: "Tổng quan lộ trình IELTS", desc: "Lộ trình 4 kỹ năng bài bản", href: "/lessons" },
    { label: "IELTS Listening", desc: "Nghe hiểu học thuật & bắt từ khóa", href: "/lessons/listening" },
    { label: "IELTS Reading", desc: "Đọc hiểu chuyên sâu & phân tích câu hỏi", href: "/lessons/reading" },
    { label: "IELTS Writing", desc: "Task 1 & Task 2 chấm chữa chi tiết", href: "/lessons/writing" },
    { label: "IELTS Speaking", desc: "Phản xạ, từ vựng & phát âm chuẩn", href: "/lessons/speaking" },
  ],
  "/resources": [
    { label: "Thư viện học liệu IELTS", desc: "Tài liệu tham chiếu & bài mẫu chuẩn", href: "/resources" },
    { label: "Đánh giá đầu vào 30 phút", desc: "Kiểm tra miễn phí 4 kỹ năng", href: "/placement" },
  ],
  "/learning-method": [
    { label: "Phương pháp AI + Giảng viên", desc: "AI đồng hành, Giáo viên dẫn dắt", href: "/learning-method" },
    { label: "Hệ thống luyện tập 4 kỹ năng", desc: "Theo dõi tiến độ & phân tích lỗi sai", href: "/lessons" },
  ],
  "/about": [
    { label: "Về ZIM Academic", desc: "Sứ mệnh đào tạo IELTS học thuật", href: "/learning-method" },
    { label: "Câu hỏi thường gặp (FAQ)", desc: "Giải đáp lộ trình & học phí", href: "/#faq" },
  ],
};

const SEARCH_ITEMS = [
  { title: "Bài đánh giá đầu vào IELTS (30 phút)", category: "Đánh giá", href: "/placement" },
  { title: "Khóa học Foundation (0 – 3.5)", category: "Khóa học", href: "/courses/ielts-foundation-35" },
  { title: "Khóa học Pre-Intermediate (3.5 – 4.5)", category: "Khóa học", href: "/courses/ielts-pre-intermediate-45" },
  { title: "Khóa học Intermediate (4.5 – 5.5)", category: "Khóa học", href: "/courses/ielts-intermediate-55" },
  { title: "Khóa học Upper-Intermediate (5.5 – 6.5)", category: "Khóa học", href: "/courses/ielts-upper-intermediate-65" },
  { title: "Khóa học Advanced (6.5 – 7.0)", category: "Khóa học", href: "/courses/ielts-advanced-70" },
  { title: "Khóa học Master (7.0 – 7.5+)", category: "Khóa học", href: "/courses/ielts-master-75" },
  { title: "Lộ trình IELTS 4 kỹ năng", category: "Lộ trình", href: "/lessons" },
  { title: "Thư viện học liệu IELTS", category: "Học liệu", href: "/resources" },
  { title: "Phương pháp AI + Giảng viên", category: "Phương pháp", href: "/learning-method" },
  { title: "Ưu đãi thành viên mới WELCOME10 (-10%)", category: "Ưu đãi", href: "/courses" },
  { title: "Đăng nhập Cổng Học viên / Giảng viên / Quản trị", category: "Tài khoản", href: "/auth/login" },
  { title: "Đăng ký tài khoản học viên mới", category: "Tài khoản", href: "/auth/register" },
];

export default function Header({ onOpenConsultation }: HeaderProps) {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [openDropdown, setOpenDropdown] = useState<string | null>(null);
  const [searchOpen, setSearchOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [mounted, setMounted] = useState(false);
  const navRef = useRef<HTMLDivElement>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuth();

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setSearchOpen((prev) => !prev);
      }
      if (e.key === "Escape") {
        setMobileMenuOpen(false);
        setOpenDropdown(null);
        setSearchOpen(false);
      }
    };
    const handleClickOutside = (e: MouseEvent) => {
      if (navRef.current && !navRef.current.contains(e.target as Node)) {
        setOpenDropdown(null);
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    document.addEventListener("mousedown", handleClickOutside);
    return () => {
      window.removeEventListener("keydown", handleKeyDown);
      document.removeEventListener("mousedown", handleClickOutside);
    };
  }, []);

  useEffect(() => {
    if (searchOpen) {
      setTimeout(() => searchInputRef.current?.focus(), 40);
    }
  }, [searchOpen]);

  useEffect(() => {
    if (typeof document === "undefined" || !mobileMenuOpen) return;
    const prevOverflow = document.body.style.overflow;
    document.body.style.overflow = "hidden";
    return () => {
      document.body.style.overflow = prevOverflow;
    };
  }, [mobileMenuOpen]);

  const roleLabels: Record<UserRole, string> = {
    student: "Học viên",
    teacher: "Giảng viên",
    admin: "Quản trị",
  };

  const roleColors: Record<UserRole, string> = {
    student: "bg-brand-soft text-brand border-edge-strong",
    teacher: "bg-teal-soft text-teal border-edge-strong",
    admin: "bg-warm-soft text-warm border-edge-strong",
  };

  const getWorkspaceUrl = (role?: UserRole) => {
    if (role === "admin") return "/portal/admin";
    if (role === "teacher") return "/portal/teacher";
    return "/portal/student";
  };

  const menuNavItems = [
    { label: "Trang chủ", href: "/", active: pathname === "/", icon: Home, hasDropdown: false },
    { label: "Khóa học", href: "/courses", active: pathname.startsWith("/courses"), icon: Layers, hasDropdown: true },
    { label: "Lộ trình IELTS", href: "/lessons", active: pathname.startsWith("/lessons"), icon: Compass, hasDropdown: true },
    { label: "Học liệu", href: "/resources", active: pathname.startsWith("/resources"), icon: BookOpen, hasDropdown: true },
    { label: "AI + Giảng viên", href: "/learning-method", active: pathname.startsWith("/learning-method"), icon: Users, hasDropdown: true },
    { label: "Về ZIM", href: "/about", active: false, icon: Info, hasDropdown: true },
  ];

  const publicNavItems = [
    ...menuNavItems.filter((i) => i.href !== "/about"),
    {
      label: "Kiểm tra đầu vào",
      href: "/placement",
      active: pathname.startsWith("/placement"),
      icon: ClipboardCheck,
      hasDropdown: false,
    },
  ];

  const roleNavItems =
    user?.role === "student"
      ? [{ label: "Không gian học viên", href: "/portal/student", active: pathname.startsWith("/portal/student"), icon: GraduationCap }]
      : user?.role === "teacher"
      ? [{ label: "Không gian giảng viên", href: "/portal/teacher", active: pathname.startsWith("/portal/teacher"), icon: Users }]
      : user?.role === "admin"
      ? [{ label: "Quản trị vận hành", href: "/portal/admin", active: pathname.startsWith("/portal/admin"), icon: Settings }]
      : [];

  const filteredSearch = SEARCH_ITEMS.filter(
    (item) =>
      item.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
      item.category.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <header className="sticky top-0 z-50 bg-white/95 dark:bg-[#0D1526]/95 backdrop-blur-md border-b border-slate-200/80 dark:border-slate-800/80 transition-colors motion-reduce:transition-none">
      <div className="max-w-[1280px] mx-auto px-3 sm:px-5 xl:px-4" ref={navRef}>
        <div className="flex items-center justify-between h-[56px] gap-1.5">
          {/* 1. ZIM Academic Brand Mark */}
          <Link
            href="/"
            aria-label="Trang chủ ZIM ACADEMIC"
            className="zim-action flex items-center gap-2 shrink-0 group rounded-lg py-1 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
          >
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#FF2E6D] to-[#DA1E39] flex items-center justify-center text-white font-extrabold text-base tracking-tight shadow-xs">
              Z
            </div>
            <div className="flex flex-col">
              <span className="font-extrabold text-[14px] text-[#0F172A] dark:text-white tracking-tight leading-none whitespace-nowrap">
                ZIM <span className="text-[#DA1E39] dark:text-blue-400">ACADEMIC</span>
              </span>
              <span className="text-[9.5px] text-slate-500 dark:text-slate-400 font-medium leading-tight mt-0.5 whitespace-nowrap">
                Đào tạo IELTS Học thuật
              </span>
            </div>
          </Link>

          {/* 2. Desktop Single-Row Navigation with Interactive Dropdowns */}
          <nav
            aria-label="Điều hướng chính"
            className="hidden xl:flex items-center gap-0.5 text-[12px] font-medium text-slate-700 dark:text-slate-200"
          >
            {menuNavItems.map((item) => {
              const Icon = item.icon;
              const isOpen = openDropdown === item.href;
              const dropdownLinks = NAV_DROPDOWNS[item.href];

              if (!item.hasDropdown) {
                return (
                  <Link
                    key={item.href}
                    href={item.href}
                    aria-current={item.active ? "page" : undefined}
                    className={`zim-action inline-flex items-center gap-1 px-2.5 py-1.5 rounded-full whitespace-nowrap focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                      item.active
                        ? "bg-[#FFF1F4] dark:bg-blue-950/60 text-[#DA1E39] dark:text-blue-300 font-semibold border border-blue-200/80 dark:border-blue-800/70"
                        : "hover:text-[#DA1E39] dark:hover:text-blue-300 hover:bg-slate-100/80 dark:hover:bg-slate-800/70 border border-transparent"
                    }`}
                  >
                    <Icon className="w-3.5 h-3.5 shrink-0" />
                    <span>{item.label}</span>
                  </Link>
                );
              }

              return (
                <div
                  key={item.href}
                  className="relative"
                  onMouseEnter={() => setOpenDropdown(item.href)}
                  onMouseLeave={() => setOpenDropdown((prev) => (prev === item.href ? null : prev))}
                >
                  <button
                    type="button"
                    aria-expanded={isOpen}
                    aria-haspopup="menu"
                    onClick={() => setOpenDropdown(isOpen ? null : item.href)}
                    className={`zim-action inline-flex items-center gap-0.5 px-2 py-1.5 rounded-full whitespace-nowrap cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                      item.active || isOpen
                        ? "bg-[#FFF1F4] dark:bg-blue-950/60 text-[#DA1E39] dark:text-blue-300 font-semibold"
                        : "hover:text-[#DA1E39] dark:hover:text-blue-300 hover:bg-slate-100/80 dark:hover:bg-slate-800/70"
                    }`}
                  >
                    <span>{item.label}</span>
                    <ChevronDown
                      className={`w-3 h-3 text-slate-400 transition-transform duration-150 ${
                        isOpen ? "rotate-180 text-[#DA1E39]" : ""
                      }`}
                    />
                  </button>

                  {isOpen && dropdownLinks && (
                    <div className="absolute left-0 top-full pt-1.5 z-50">
                      <div
                        role="menu"
                        className="w-64 rounded-xl bg-white dark:bg-[#131E33] border border-slate-200 dark:border-slate-700/80 shadow-xl py-1.5"
                      >
                        {dropdownLinks.map((sub) => (
                          <Link
                            key={sub.href + sub.label}
                            href={sub.href}
                            role="menuitem"
                            onClick={() => setOpenDropdown(null)}
                            className="block px-3.5 py-2 hover:bg-[#FFF1F4] dark:hover:bg-slate-800/80 transition-colors"
                          >
                            <p className="text-[13px] font-semibold text-slate-900 dark:text-slate-100">
                              {sub.label}
                            </p>
                            <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-snug">
                              {sub.desc}
                            </p>
                          </Link>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              );
            })}
          </nav>

          {/* 3. Desktop Actions: Search + Theme Toggle + Kiểm tra đầu vào + Đăng ký ngay */}
          <div className="hidden xl:flex items-center gap-1.5 shrink-0">
            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              aria-label="Tìm kiếm khóa học và học liệu"
              title="Tìm kiếm"
              className="zim-action w-8 h-8 rounded-full bg-slate-100/90 dark:bg-slate-800 hover:bg-slate-200/80 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 flex items-center justify-center cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.96]"
            >
              <Search className="w-3.5 h-3.5" />
            </button>

            <ThemeToggle />

            {(!user || user.role === "student") && (
              <Link
                href="/placement"
                className="zim-action inline-flex items-center gap-1 px-2.5 py-1.5 rounded-full bg-[#FFF1F4] dark:bg-blue-950/50 hover:bg-[#FFE0E7] dark:hover:bg-blue-900/60 text-[#DA1E39] dark:text-blue-300 border border-blue-200/80 dark:border-blue-800/70 text-[12px] font-semibold whitespace-nowrap focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
              >
                <ClipboardCheck className="w-3.5 h-3.5 shrink-0" />
                <span>Kiểm tra đầu vào</span>
              </Link>
            )}

            {user ? (
              <div className="flex items-center gap-1.5">
                <Link
                  href={getWorkspaceUrl(user.role)}
                  title="Mở không gian làm việc"
                  className="zim-action flex items-center gap-2 px-2.5 py-1 rounded-full bg-surface-elevated hover:bg-surface-subtle border border-edge-strong focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
                >
                  <div className="w-6 h-6 rounded-full bg-brand-solid text-brand-fg font-bold text-xs flex items-center justify-center shrink-0">
                    {user.fullName.charAt(0).toUpperCase()}
                  </div>
                  <span className="text-xs font-semibold text-ink max-w-[90px] truncate">
                    {user.fullName}
                  </span>
                  <span className={`text-[10px] font-bold px-1.5 py-0.5 rounded-full border ${roleColors[user.role]}`}>
                    {roleLabels[user.role]}
                  </span>
                </Link>

                <ActionButton
                  variant="ghost"
                  size="icon"
                  onClick={() => logout()}
                  title="Đăng xuất"
                  aria-label="Đăng xuất"
                  className="!h-8 !w-8 text-ink-muted hover:!text-danger hover:!bg-danger-soft"
                >
                  <LogOut className="w-3.5 h-3.5" />
                </ActionButton>
              </div>
            ) : (
              <div className="flex items-center gap-1.5">
                <Link
                  href="/auth/login"
                  className="zim-action inline-flex items-center gap-1 px-2.5 py-1.5 rounded-full text-slate-700 dark:text-slate-200 hover:text-[#DA1E39] dark:hover:text-blue-300 hover:bg-slate-100/90 dark:hover:bg-slate-800 text-[12px] font-semibold whitespace-nowrap focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
                >
                  <LogIn className="w-3.5 h-3.5 shrink-0" />
                  <span>Đăng nhập</span>
                </Link>
                <Link
                  href="/auth/register"
                  className="zim-action inline-flex items-center gap-1 px-3 py-1.5 rounded-full bg-gradient-to-r from-[#FF2E6D] to-[#DA1E39] hover:from-[#DA1E39] hover:to-[#B91730] text-white text-[12px] font-semibold shadow-sm whitespace-nowrap focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
                >
                  <span>Đăng ký</span>
                  <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
                </Link>
              </div>
            )}
          </div>

          {/* 4. Mobile / Tablet Controls (< 1280px) */}
          <div className="xl:hidden flex items-center gap-1.5 shrink-0">
            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              aria-label="Tìm kiếm"
              className="w-9 h-9 rounded-full bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200 flex items-center justify-center"
            >
              <Search className="w-4 h-4" />
            </button>
            <ThemeToggle className="hidden sm:inline-flex" />
            <ActionButton
              variant="icon"
              size="icon"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              aria-label="Mở menu điều hướng"
              aria-expanded={mobileMenuOpen}
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </ActionButton>
          </div>
        </div>
      </div>

      {/* Interactive Search Modal */}
      {searchOpen &&
        mounted &&
        createPortal(
          <div className="fixed inset-0 z-[9999] flex items-start justify-center pt-20 px-4">
            <div
              className="fixed inset-0 bg-slate-900/50 backdrop-blur-[2px]"
              onClick={() => setSearchOpen(false)}
            />
            <div
              role="dialog"
              aria-modal="true"
              aria-label="Tìm kiếm trên ZIM Academic"
              className="relative z-10 w-full max-w-lg rounded-2xl bg-white dark:bg-[#131E33] border border-slate-200 dark:border-slate-700 shadow-2xl overflow-hidden"
            >
              <div className="flex items-center gap-2.5 px-4 py-3 border-b border-slate-200 dark:border-slate-700">
                <Search className="w-4 h-4 text-slate-400 shrink-0" />
                <input
                  ref={searchInputRef}
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Tìm khóa học IELTS, lộ trình, đánh giá đầu vào..."
                  className="w-full bg-transparent text-sm text-slate-900 dark:text-white placeholder:text-slate-400 focus:outline-none"
                />
                <button
                  type="button"
                  onClick={() => setSearchOpen(false)}
                  aria-label="Đóng tìm kiếm"
                  className="p-1 rounded-md text-slate-400 hover:text-slate-700 dark:hover:text-slate-200"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
              <div className="max-h-72 overflow-y-auto p-2 space-y-1">
                {filteredSearch.length === 0 ? (
                  <p className="text-xs text-slate-500 text-center py-6">
                    Không tìm thấy kết quả phù hợp.
                  </p>
                ) : (
                  filteredSearch.map((item) => (
                    <button
                      key={item.href + item.title}
                      type="button"
                      onClick={() => {
                        setSearchOpen(false);
                        setSearchQuery("");
                        router.push(item.href);
                      }}
                      className="w-full flex items-center justify-between gap-2 px-3 py-2 rounded-lg text-left hover:bg-[#FFF1F4] dark:hover:bg-slate-800 transition-colors cursor-pointer"
                    >
                      <span className="text-sm font-medium text-slate-800 dark:text-slate-100">
                        {item.title}
                      </span>
                      <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 shrink-0">
                        {item.category}
                      </span>
                    </button>
                  ))
                )}
              </div>
            </div>
          </div>,
          document.body
        )}

      {/* Mobile / Tablet Responsive Drawer */}
      {mobileMenuOpen &&
        mounted &&
        createPortal(
          <div className="fixed inset-0 z-[9999] xl:hidden flex">
            <div
              className="zim-modal-backdrop fixed inset-0 bg-footer/70 backdrop-blur-[2px]"
              onClick={() => setMobileMenuOpen(false)}
            />

            <div
              role="dialog"
              aria-modal="true"
              aria-label="Menu điều hướng di động"
              className="zim-modal-panel relative ml-auto w-full max-w-[340px] bg-canvas border-l border-edge h-dvh shadow-xl flex flex-col justify-between z-10"
            >
              <div className="min-h-0 overflow-y-auto">
                <div className="flex items-center justify-between px-4 py-3 border-b border-edge bg-surface">
                  <Link
                    href="/"
                    onClick={() => setMobileMenuOpen(false)}
                    className="zim-action flex items-center gap-2 min-w-0 rounded-md"
                  >
                    <div className="w-7 h-7 rounded-md bg-brand-solid flex items-center justify-center text-brand-fg font-bold text-sm shrink-0">
                      Z
                    </div>
                    <span className="font-bold text-sm text-ink truncate">
                      ZIM ACADEMIC
                    </span>
                  </Link>
                  <ActionButton
                    variant="ghost"
                    size="icon"
                    onClick={() => setMobileMenuOpen(false)}
                    aria-label="Đóng menu"
                    className="!h-9 !w-9 !min-h-[36px] !min-w-[36px]"
                  >
                    <X className="w-4 h-4" />
                  </ActionButton>
                </div>

                <nav aria-label="Điều hướng di động" className="p-3 space-y-1">
                  {publicNavItems.map((item) => {
                    const Icon = item.icon;
                    return (
                      <Link
                        key={item.href}
                        href={item.href}
                        onClick={() => setMobileMenuOpen(false)}
                        aria-current={item.active ? "page" : undefined}
                        className={`zim-action flex items-center justify-between gap-2.5 px-3 py-2.5 rounded-lg text-sm font-semibold ${
                          item.active
                            ? "bg-surface-elevated text-brand border border-edge-strong"
                            : "text-ink hover:bg-surface border border-transparent"
                        }`}
                      >
                        <span className="flex items-center gap-2.5 min-w-0">
                          <Icon className="w-4 h-4 text-brand shrink-0" />
                          <span className="truncate">{item.label}</span>
                        </span>
                        <ArrowRight className="w-3.5 h-3.5 text-ink-muted shrink-0" />
                      </Link>
                    );
                  })}

                  {roleNavItems.map((item) => {
                    const Icon = item.icon;
                    return (
                      <Link
                        key={item.href}
                        href={item.href}
                        onClick={() => setMobileMenuOpen(false)}
                        className="zim-action flex items-center justify-between gap-2.5 px-3 py-2.5 rounded-lg text-sm font-semibold bg-surface-elevated text-brand border border-edge-strong"
                      >
                        <span className="flex items-center gap-2.5 min-w-0">
                          <Icon className="w-4 h-4 shrink-0" />
                          <span className="truncate">{item.label}</span>
                        </span>
                        <ArrowRight className="w-3.5 h-3.5 shrink-0" />
                      </Link>
                    );
                  })}

                  {onOpenConsultation && (
                    <button
                      type="button"
                      onClick={() => {
                        setMobileMenuOpen(false);
                        onOpenConsultation();
                      }}
                      className="zim-action w-full flex items-center justify-between gap-2.5 px-3 py-2.5 rounded-lg text-sm font-semibold text-ink hover:bg-surface text-left cursor-pointer"
                    >
                      <span className="flex items-center gap-2.5 min-w-0">
                        <MessageSquareText className="w-4 h-4 text-teal shrink-0" />
                        <span className="truncate">Tư vấn chọn lộ trình</span>
                      </span>
                      <ArrowRight className="w-3.5 h-3.5 text-ink-muted shrink-0" />
                    </button>
                  )}
                </nav>

                <div className="px-3 py-2.5 mx-3 rounded-lg bg-surface border border-edge flex items-center justify-between gap-2">
                  <span className="text-xs font-semibold text-ink-secondary">Giao diện</span>
                  <ThemeToggle />
                </div>
              </div>

              <div className="p-3 border-t border-edge bg-surface space-y-2 shrink-0">
                {user ? (
                  <div className="space-y-2">
                    <div className="flex items-center justify-between gap-2 px-1">
                      <span className="text-xs font-bold text-ink truncate">
                        {user.fullName}
                      </span>
                      <span className={`text-xs font-semibold px-2 py-0.5 rounded border shrink-0 ${roleColors[user.role]}`}>
                        {roleLabels[user.role]}
                      </span>
                    </div>
                    <div className="grid grid-cols-2 gap-2">
                      <ActionButton
                        href={getWorkspaceUrl(user.role)}
                        variant="primary"
                        size="sm"
                        onClick={() => setMobileMenuOpen(false)}
                      >
                        <span>Vào cổng</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </ActionButton>
                      <ActionButton
                        variant="outline"
                        size="sm"
                        onClick={() => {
                          setMobileMenuOpen(false);
                          logout();
                        }}
                      >
                        <LogOut className="w-3.5 h-3.5" />
                        <span>Đăng xuất</span>
                      </ActionButton>
                    </div>
                  </div>
                ) : (
                  <div className="space-y-2">
                    <ActionButton
                      href="/placement"
                      variant="primary"
                      size="md"
                      className="w-full"
                      onClick={() => setMobileMenuOpen(false)}
                    >
                      <span>Kiểm tra đầu vào</span>
                      <ArrowRight className="w-4 h-4" />
                    </ActionButton>
                    <div className="grid grid-cols-2 gap-2">
                      <ActionButton
                        href="/auth/login"
                        variant="secondary"
                        size="sm"
                        onClick={() => setMobileMenuOpen(false)}
                      >
                        <LogIn className="w-3.5 h-3.5" />
                        <span>Đăng nhập</span>
                      </ActionButton>
                      <ActionButton
                        href="/auth/register"
                        variant="outline"
                        size="sm"
                        onClick={() => setMobileMenuOpen(false)}
                      >
                        <span>Đăng ký ngay</span>
                      </ActionButton>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </div>,
          document.body
        )}
    </header>
  );
}

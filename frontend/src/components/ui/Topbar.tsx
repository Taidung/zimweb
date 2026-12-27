"use client";

import React, { useEffect, useRef, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { Menu, Search, ExternalLink, LogOut, X, ArrowRight } from "lucide-react";
import { useAuth } from "@/context/AuthContext";
import { ThemeToggle } from "@/components/ThemeToggle";

export interface TopbarNavItem {
  id: string;
  label: string;
  groupTitle?: string;
}

interface TopbarProps {
  onOpenMobileMenu: () => void;
  environment?: "Preview" | "Production";
  isConnected?: boolean;
  roleName: string;
  userName?: string;
  userEmail?: string;
  avatarLetter?: string;
  searchValue?: string;
  onSearchChange?: (val: string) => void;
  searchPlaceholder?: string;
  navItems?: TopbarNavItem[];
  onSelectNav?: (id: string) => void;
  className?: string;
}

function foldViText(text: string): string {
  return text
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/đ/g, "d")
    .replace(/Đ/g, "D")
    .toLowerCase()
    .trim();
}

export function Topbar({
  onOpenMobileMenu,
  environment = "Preview",
  isConnected = true,
  roleName,
  userName,
  userEmail,
  avatarLetter,
  searchValue,
  onSearchChange,
  searchPlaceholder = "Tìm kiếm nhanh... (Ctrl+K)",
  navItems,
  onSelectNav,
  className = "",
}: TopbarProps) {
  const { logout, user } = useAuth();
  const router = useRouter();
  const searchInputRef = useRef<HTMLInputElement>(null);
  const searchWrapRef = useRef<HTMLDivElement>(null);
  const [dropdownOpen, setDropdownOpen] = useState(false);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        if (searchInputRef.current) {
          e.preventDefault();
          searchInputRef.current.focus();
          setDropdownOpen(true);
        }
      } else if (e.key === "Escape") {
        setDropdownOpen(false);
      }
    };
    const onClickOut = (e: MouseEvent) => {
      if (searchWrapRef.current && !searchWrapRef.current.contains(e.target as Node)) {
        setDropdownOpen(false);
      }
    };
    window.addEventListener("keydown", onKey);
    document.addEventListener("mousedown", onClickOut);
    return () => {
      window.removeEventListener("keydown", onKey);
      document.removeEventListener("mousedown", onClickOut);
    };
  }, []);

  const queryFolded = foldViText(searchValue || "");
  const matchedNavItems =
    queryFolded && navItems?.length
      ? navItems
          .filter(
            (item) =>
              foldViText(item.label).includes(queryFolded) ||
              foldViText(item.groupTitle || "").includes(queryFolded)
          )
          .slice(0, 6)
      : [];

  const handleJumpToTab = (id: string) => {
    onSelectNav?.(id);
    setDropdownOpen(false);
  };

  const handleLogout = async () => {
    try {
      await logout();
    } catch (e) {
      console.warn("Logout error:", e);
    }
    router.push("/");
  };

  const rawName = userName || user?.fullName || (user?.email ? user.email.split("@")[0] : "Quản trị viên");
  const displayName =
    /admin system/i.test(rawName) ? "Ban Quản trị ZIM WEB" : rawName;
  const displayEmail = userEmail || user?.email || "admin@zimweb.vn";
  const displayAvatar = avatarLetter || (displayName ? displayName[0].toUpperCase() : "A");
  return (
    <header
      className={`h-16 bg-[#F4F7FA]/95 backdrop-blur-sm dark:bg-[#12131A] border-b border-slate-300/80 dark:border-slate-800 px-4 sm:px-6 flex items-center justify-between gap-4 sticky top-0 z-30 shadow-2xs transition-colors ${className}`}
    >
      {/* Left: Mobile Toggle & Search */}
      <div className="flex items-center gap-3 flex-1">
        <button
          onClick={onOpenMobileMenu}
          className="lg:hidden p-2 text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 rounded-lg transition-colors"
          title="Mở menu điều hướng"
        >
          <Menu className="w-5 h-5" />
        </button>

        {onSearchChange !== undefined && (
          <div ref={searchWrapRef} className="relative max-w-xs sm:max-w-sm w-full hidden sm:block">
            <Search className="w-4 h-4 text-slate-400 dark:text-slate-500 absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
            <input
              ref={searchInputRef}
              type="text"
              value={searchValue || ""}
              onFocus={() => setDropdownOpen(true)}
              onChange={(e) => {
                onSearchChange(e.target.value);
                setDropdownOpen(true);
              }}
              onKeyDown={(e) => {
                if (e.key === "Enter" && matchedNavItems.length > 0 && onSelectNav) {
                  e.preventDefault();
                  handleJumpToTab(matchedNavItems[0].id);
                }
              }}
              placeholder={searchPlaceholder}
              aria-label="Tìm kiếm nhanh trong không gian làm việc"
              className="w-full pl-9 pr-8 py-1.5 text-xs bg-slate-50 dark:bg-slate-900/80 border border-slate-200 dark:border-slate-700 rounded-lg text-slate-800 dark:text-slate-100 placeholder-slate-400 dark:placeholder-slate-500 focus:bg-white dark:focus:bg-slate-900 focus:outline-hidden focus:ring-2 focus:ring-blue-500/20 focus:border-blue-600 transition-all"
            />
            {searchValue && (
              <button
                type="button"
                onClick={() => {
                  onSearchChange("");
                  setDropdownOpen(false);
                }}
                aria-label="Xóa từ khóa tìm kiếm"
                className="absolute right-2 top-1/2 -translate-y-1/2 p-0.5 text-slate-400 hover:text-slate-700 dark:hover:text-slate-200 rounded"
              >
                <X className="w-3.5 h-3.5" />
              </button>
            )}
            {dropdownOpen && matchedNavItems.length > 0 && onSelectNav && (
              <div
                role="listbox"
                aria-label="Kết quả chuyển nhanh"
                className="absolute left-0 right-0 top-full mt-1.5 rounded-xl bg-white dark:bg-[#161923] border border-slate-200 dark:border-slate-700 shadow-xl py-1 z-50"
              >
                {matchedNavItems.map((item) => (
                  <button
                    key={item.id}
                    type="button"
                    role="option"
                    aria-selected={false}
                    onClick={() => handleJumpToTab(item.id)}
                    className="w-full px-3 py-2 text-left flex items-center justify-between gap-2 hover:bg-slate-100 dark:hover:bg-slate-800/80 text-xs transition-colors"
                  >
                    <span className="min-w-0">
                      <span className="font-semibold text-slate-900 dark:text-slate-100 block truncate">
                        {item.label}
                      </span>
                      {item.groupTitle && (
                        <span className="text-[10px] text-slate-500 dark:text-slate-400 block truncate">
                          {item.groupTitle}
                        </span>
                      )}
                    </span>
                    <ArrowRight className="w-3.5 h-3.5 text-slate-400 shrink-0" />
                  </button>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Right: Theme Toggle, Connection State, Home Link, User Info */}
      <div className="flex items-center gap-2 sm:gap-3 shrink-0">
        {!isConnected && (
          <span
            title={`Chế độ ngoại tuyến / Gián đoạn máy chủ (${environment})`}
            className="hidden md:inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-amber-100 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 border border-amber-300/70 text-[10px] font-semibold"
          >
            Ngoại tuyến
          </span>
        )}
        <ThemeToggle />

        {/* Home Link */}
        <Link
          href="/"
          className="p-1.5 text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 rounded-lg transition-colors hidden sm:flex items-center gap-1 text-xs font-semibold"
          title="Trang chủ công khai"
        >
          <ExternalLink className="w-3.5 h-3.5" />
          <span>Trang chủ</span>
        </Link>

        {/* User Identity Chip */}
        <div className="flex items-center gap-2 pl-2 border-l border-slate-200 dark:border-slate-700">
          <div className="w-8 h-8 rounded-full bg-[#9E1428] dark:bg-blue-600 text-white font-bold flex items-center justify-center text-xs shadow-xs">
            {displayAvatar}
          </div>
          <div className="hidden lg:block text-left text-xs leading-tight">
            <span className="font-bold text-slate-900 dark:text-slate-100 block truncate max-w-[130px]">{displayName}</span>
            <span className="text-[10px] text-slate-500 dark:text-slate-400 block truncate max-w-[130px]">{roleName}</span>
          </div>
        </div>

        {/* Logout Button */}
        <button
          onClick={handleLogout}
          className="p-1.5 text-slate-500 dark:text-slate-400 hover:text-rose-600 dark:hover:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/50 rounded-lg transition-colors flex items-center gap-1.5 text-xs font-semibold"
          title="Đăng xuất khỏi hệ thống"
          aria-label="Đăng xuất"
        >
          <LogOut className="w-3.5 h-3.5" />
          <span className="hidden sm:inline">Đăng xuất</span>
        </button>
      </div>
    </header>
  );
}

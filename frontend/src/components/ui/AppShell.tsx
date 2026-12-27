"use client";

import React, { useState } from "react";
import { RoleSidebar, NavGroup } from "./RoleSidebar";
import { Topbar } from "./Topbar";
import { X } from "lucide-react";

interface AppShellProps {
  roleTitle: string;
  roleBadge: string;
  groups: NavGroup[];
  activeId: string;
  onSelect: (id: string) => void;
  children: React.ReactNode;
  userName?: string;
  userEmail?: string;
  avatarLetter?: string;
  isConnected?: boolean;
  environment?: "Preview" | "Production";
  searchValue?: string;
  onSearchChange?: (val: string) => void;
  searchPlaceholder?: string;
}

export function AppShell({
  roleTitle,
  roleBadge,
  groups,
  activeId,
  onSelect,
  children,
  userName,
  userEmail,
  avatarLetter,
  isConnected = true,
  environment = "Preview",
  searchValue,
  onSearchChange,
  searchPlaceholder,
}: AppShellProps) {
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false);
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const handleSelectNav = (id: string) => {
    onSelect(id);
    setMobileMenuOpen(false);
  };

  return (
    <div className="min-h-screen bg-[#EEF2F6] dark:bg-[#070913] text-slate-900 dark:text-slate-100 flex flex-row transition-colors">
      {/* 1. Desktop Persistent Sidebar */}
      <div className="hidden lg:flex shrink-0 sticky top-0 h-screen z-40">
        <RoleSidebar
          roleTitle={roleTitle}
          roleBadge={roleBadge}
          groups={groups}
          activeId={activeId}
          onSelect={handleSelectNav}
          collapsed={sidebarCollapsed}
          onToggleCollapse={() => setSidebarCollapsed(!sidebarCollapsed)}
          className="h-full"
        />
      </div>

      {/* 2. Mobile Drawer Sidebar */}
      {mobileMenuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          {/* Backdrop */}
          <div
            onClick={() => setMobileMenuOpen(false)}
            className="fixed inset-0 bg-slate-900/60 backdrop-blur-xs transition-opacity"
          />

          {/* Slide Drawer */}
          <div className="relative w-72 max-w-[85vw] h-full bg-[#E4EAF1] dark:bg-[#12131A] z-10 flex flex-col shadow-2xl animate-in slide-in-from-left duration-200">
            <button
              onClick={() => setMobileMenuOpen(false)}
              aria-label="Đóng menu điều hướng"
              className="absolute top-4 right-4 p-2 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white rounded-lg transition-colors z-20"
            >
              <X className="w-5 h-5" />
            </button>
            <RoleSidebar
              roleTitle={roleTitle}
              roleBadge={roleBadge}
              groups={groups}
              activeId={activeId}
              onSelect={handleSelectNav}
              collapsed={false}
              className="h-full border-r-0"
            />
          </div>
        </div>
      )}

      {/* 3. Main Workspace Area */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Topbar */}
        <Topbar
          onOpenMobileMenu={() => setMobileMenuOpen(true)}
          roleName={roleBadge}
          userName={userName}
          userEmail={userEmail}
          avatarLetter={avatarLetter}
          isConnected={isConnected}
          environment={environment}
          searchValue={searchValue}
          onSearchChange={onSearchChange}
          searchPlaceholder={searchPlaceholder}
          navItems={groups.flatMap((g) =>
            g.items.map((item) => ({ id: item.id, label: item.label, groupTitle: g.groupTitle }))
          )}
          onSelectNav={handleSelectNav}
        />

        {/* Content View */}
        <main className="flex-1 p-4 sm:p-6 lg:p-8 pb-24 sm:pb-24 max-w-7xl w-full mx-auto space-y-6">
          {children}
        </main>
      </div>
    </div>
  );
}

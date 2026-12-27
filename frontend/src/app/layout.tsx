import type { Metadata } from "next";
import { Be_Vietnam_Pro, IBM_Plex_Mono } from "next/font/google";
import "./globals.css";
import { AuthProvider } from "@/context/AuthContext";
import { ThemeProvider } from "@/context/ThemeContext";
import { GuestConversionProvider } from "@/context/GuestConversionContext";
import GuestVoucherPopup from "@/components/GuestVoucherPopup";

const fontSans = Be_Vietnam_Pro({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600", "700"],
  variable: "--font-sans",
  display: "swap",
});

const fontMono = IBM_Plex_Mono({
  subsets: ["latin", "vietnamese"],
  weight: ["400", "500", "600"],
  variable: "--font-mono",
  display: "swap",
});

export const metadata: Metadata = {
  title: "ZIM — Chương trình Đào tạo IELTS Học thuật (Giảng viên & Tự luyện Cá nhân hóa)",
  description:
    "Nền tảng đào tạo IELTS học thuật theo trình độ đầu vào thực tế, kết hợp lớp học trực tuyến cùng giảng viên và hệ thống tự luyện có dẫn nguồn.",
};

const THEME_INIT_SCRIPT = `
(function() {
  try {
    var mode = localStorage.getItem('zim_theme_mode') || 'system';
    var isDark = mode === 'dark' || (mode === 'system' && window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches);
    if (isDark) {
      document.documentElement.classList.add('dark');
      document.documentElement.style.colorScheme = 'dark';
    } else {
      document.documentElement.classList.remove('dark');
      document.documentElement.style.colorScheme = 'light';
    }
  } catch (e) {}
})();
`;

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="vi"
      suppressHydrationWarning
      className={`scroll-smooth ${fontSans.variable} ${fontMono.variable}`}
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
      </head>
      <body className="font-sans antialiased min-h-screen flex flex-col bg-canvas text-ink overflow-x-hidden">
        <ThemeProvider>
          <AuthProvider>
            <GuestConversionProvider>
              {children}
              <GuestVoucherPopup />
            </GuestConversionProvider>
          </AuthProvider>
        </ThemeProvider>
      </body>
    </html>
  );
}

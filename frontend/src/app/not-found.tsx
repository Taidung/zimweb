import Link from "next/link";
import Header from "@/components/Header";
import Footer from "@/components/Footer";

export default function NotFound() {
  return (
    <div className="min-h-screen flex flex-col bg-[#faf9f6] dark:bg-[#0b1120] text-slate-900 dark:text-slate-100">
      <Header />
      <main className="flex-1 flex flex-col items-center justify-center px-4 py-16 text-center">
        <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-bold bg-blue-50 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 border border-blue-200 dark:border-blue-800 mb-4">
          Lỗi 404 • Không tìm thấy trang
        </span>
        <h1 className="text-3xl sm:text-4xl font-extrabold tracking-tight text-slate-900 dark:text-white">
          Trang bạn tìm kiếm không tồn tại
        </h1>
        <p className="mt-3 max-w-md text-sm text-slate-600 dark:text-slate-300 leading-relaxed">
          Đường dẫn có thể đã thay đổi hoặc chưa được phát hành. Bạn có thể quay về trang chủ hoặc khám phá danh mục khóa học IELTS.
        </p>
        <div className="mt-6 flex flex-wrap items-center justify-center gap-3">
          <Link
            href="/"
            className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white text-sm font-bold transition shadow-sm"
          >
            Về Trang chủ
          </Link>
          <Link
            href="/courses"
            className="px-5 py-2.5 rounded-xl bg-white dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 border border-slate-200 dark:border-slate-700 text-sm font-bold transition"
          >
            Xem Khóa học IELTS
          </Link>
        </div>
      </main>
      <Footer />
    </div>
  );
}

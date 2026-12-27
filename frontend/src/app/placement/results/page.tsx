"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { ThemeToggle } from "@/components/ThemeToggle";
import ActionButton from "@/components/ui/ActionButton";
import { useGuestConversion } from "@/context/GuestConversionContext";
import {
  AlertTriangle,
  CheckCircle2,
  BookOpen,
  Headphones,
  Edit3,
  Mic,
  MicOff,
  Sparkles,
  ArrowRight,
  ShieldCheck,
  TrendingUp,
  UserPlus,
} from "lucide-react";

function PlacementResultsContent() {
  const searchParams = useSearchParams();
  const queryToken = searchParams.get("session_token") || "";

  const { markAIConsultationPending, evaluatePlacementResultsReady } = useGuestConversion();

  const [resultData, setResultData] = useState<any>(null);
  const [resolvedToken, setResolvedToken] = useState<string>(queryToken);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [resultsUiRendered, setResultsUiRendered] = useState(false);

  useEffect(() => {
    markAIConsultationPending();
    let mounted = true;

    async function loadResults() {
      let cached: any = null;
      let storedToken = "";
      try {
        storedToken = sessionStorage.getItem("zim_guest_token") || "";
        const rawCached = sessionStorage.getItem("zim_placement_result");
        if (rawCached) {
          cached = JSON.parse(rawCached);
        }
      } catch {}

      const effectiveToken = queryToken || cached?.session_token || storedToken;
      if (effectiveToken) {
        setResolvedToken(effectiveToken);
        try {
          sessionStorage.setItem("zim_guest_token", effectiveToken);
        } catch {}
      }

      if (cached && (!queryToken || cached.session_token === queryToken || !cached.session_token)) {
        if (mounted) {
          setResultData(cached);
          setLoading(false);
        }
        return;
      }

      if (effectiveToken) {
        try {
          const res = await fetch(`/api/v1/assessment/placement/guest/${encodeURIComponent(effectiveToken)}`);
          if (!res.ok) throw new Error("Không thể tải kết quả bài kiểm tra.");
          const data = await res.json();
          if (mounted) {
            setResultData(data);
            try {
              sessionStorage.setItem("zim_placement_result", JSON.stringify(data));
            } catch {}
            setLoading(false);
          }
        } catch (err: any) {
          if (mounted) {
            setErrorMsg(err.message || "Không thể tải kết quả.");
            setLoading(false);
          }
        }
      } else {
        if (mounted) {
          setLoading(false);
          setErrorMsg("Thiếu mã phiên chẩn đoán session_token.");
        }
      }
    }

    loadResults();
    return () => {
      mounted = false;
    };
  }, [queryToken, markAIConsultationPending]);

  const scores = resultData?.scores || {};
  const sectionResults = resultData?.section_results || {};
  const overallBand = resultData?.overall_band ?? scores.overall_band;
  const recom = resultData?.recommendations || scores.recommendations || null;
  const bestFitCourse = recom?.best_fit_course || null;
  const explanationVi = recom?.explanation_vi || "";
  const aiConsultationFailed =
    resultData?.ai_consultation_status === "FAILED" ||
    resultData?.ai_consultation_status === "ERROR" ||
    resultData?.ai_consultation_status === "PENDING";
  const aiConsultationValid = Boolean(
    !aiConsultationFailed && bestFitCourse?.title && explanationVi
  );
  const placementValid = Boolean(resultData && overallBand !== undefined && resolvedToken);
  const resultSaved = Boolean(
    resultData &&
      resolvedToken &&
      ["SUBMITTED", "CLAIMED", "EVALUATED", "GRADED"].includes(String(resultData.status || "SUBMITTED"))
  );

  useEffect(() => {
    if (!loading && !errorMsg && placementValid && resultSaved && aiConsultationValid) {
      const frame = requestAnimationFrame(() => {
        setResultsUiRendered(true);
      });
      return () => cancelAnimationFrame(frame);
    }
    setResultsUiRendered(false);
  }, [loading, errorMsg, placementValid, resultSaved, aiConsultationValid]);

  useEffect(() => {
    if (loading || errorMsg) {
      markAIConsultationPending();
      return;
    }

    evaluatePlacementResultsReady({
      sessionToken: resolvedToken,
      placementValid,
      resultSaved,
      aiConsultationValid,
      resultsUiRendered,
    });
  }, [
    loading,
    errorMsg,
    resolvedToken,
    placementValid,
    resultSaved,
    aiConsultationValid,
    resultsUiRendered,
    evaluatePlacementResultsReady,
    markAIConsultationPending,
  ]);

  if (loading) {
    return (
      <div className="min-h-screen bg-canvas text-ink flex items-center justify-center p-6 text-center">
        <div className="space-y-4">
          <div className="w-10 h-10 border-3 border-brand border-t-transparent rounded-full animate-spin mx-auto" />
          <p className="text-sm font-bold text-ink">
            Đang tổng hợp kết quả và phân tích lộ trình...
          </p>
        </div>
      </div>
    );
  }

  if (errorMsg || !resultData) {
    return (
      <div className="min-h-screen bg-canvas text-ink flex items-center justify-center p-6 text-center">
        <div className="max-w-md bg-surface-elevated p-8 rounded-xl border border-edge-strong space-y-4">
          <AlertTriangle className="w-10 h-10 text-warm mx-auto" />
          <h2 className="text-lg font-bold text-ink">Không tìm thấy kết quả</h2>
          <p className="text-xs text-ink-secondary">
            {errorMsg || "Vui lòng hoàn thành bài kiểm tra để xem kết quả."}
          </p>
          <ActionButton href="/placement" variant="primary" size="sm">
            Làm bài kiểm tra chẩn đoán
          </ActionButton>
        </div>
      </div>
    );
  }

  const isSpeakingAssessed = scores.speaking_status === "ASSESSED";
  const writingEvaluation = sectionResults.writing?.evaluations?.[0] || {};
  const writingCriteria = writingEvaluation.criteria_breakdown || {};
  const registerHref = resolvedToken
    ? `/auth/register?claim_token=${encodeURIComponent(resolvedToken)}`
    : "/auth/register";

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col">
      {/* Header */}
      <header className="bg-surface/95 backdrop-blur-md border-b border-edge sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-3">
          <Link
            href="/"
            className="zim-action flex items-center space-x-2.5 group shrink-0 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
          >
            <div className="w-9 h-9 rounded-lg bg-brand-solid flex items-center justify-center font-bold text-brand-fg text-base">
              Z
            </div>
            <span className="font-bold text-lg tracking-tight text-ink">
              ZIM <span className="text-xs font-semibold tracking-[0.06em] text-brand">ACADEMIC</span>
            </span>
          </Link>
          <div className="flex items-center gap-2.5 sm:gap-3">
            <ThemeToggle />
            <Link
              href="/courses"
              className="zim-action hidden sm:inline-block text-xs sm:text-sm text-ink-secondary hover:text-ink font-medium rounded px-2 py-1 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
            >
              Khóa học
            </Link>
            <Link
              href={registerHref}
              data-testid="results-header-claim-cta"
              className="zim-action px-3.5 py-2 rounded-lg bg-brand-solid hover:bg-brand-solid-hover text-brand-fg text-xs font-bold flex items-center space-x-1.5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
            >
              <UserPlus className="w-3.5 h-3.5" />
              <span>Đăng ký và lưu kết quả</span>
            </Link>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="flex-1 max-w-5xl w-full mx-auto px-4 sm:px-6 py-8 space-y-8 pb-24">
        {/* Indicative Disclaimer */}
        <div className="p-4 rounded-xl bg-brand-soft border border-edge-strong text-ink flex items-start space-x-3">
          <ShieldCheck className="w-5 h-5 text-brand flex-shrink-0 mt-0.5" />
          <div className="text-xs leading-relaxed text-ink-secondary">
            <strong className="block text-sm font-bold text-ink mb-0.5">
              KẾT QUẢ ĐÁNH GIÁ CHẨN ĐOÁN NỘI BỘ (KHÔNG CHÍNH THỨC)
            </strong>
            Điểm số bên dưới được ước tính dựa trên bài làm thực tế và tiêu chí chấm IELTS để định hướng lộ trình học tập, không thay thế chứng chỉ IELTS quốc tế chính thức.
          </div>
        </div>

        {/* OVERALL SCORE */}
        <div className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong grid grid-cols-1 md:grid-cols-3 gap-6 items-center">
          <div className="md:col-span-1 text-center md:border-r md:border-edge md:pr-6 space-y-2">
            <span className="text-xs font-semibold text-ink-muted block">
              Điểm Chẩn Đoán Ước Tính
            </span>
            <div className="w-28 h-28 mx-auto rounded-full bg-brand-solid flex flex-col items-center justify-center text-brand-fg">
              <span className="text-3xl zim-num font-bold tracking-tight">{overallBand ?? "—"}</span>
              <span className="text-xs font-semibold text-brand-fg/85">Overall Band</span>
            </div>
            <p className="text-xs text-ink-muted">
              {isSpeakingAssessed ? "Đánh giá trên 4 kỹ năng" : "Ước tính trên 3 kỹ năng (Listening, Reading, Writing)"}
            </p>
          </div>

          <div className="md:col-span-2 space-y-3">
            <h3 className="text-lg font-bold text-ink flex items-center space-x-2">
              <TrendingUp className="w-5 h-5 text-teal" />
              <span>Tổng quan Năng lực 4 Kỹ năng</span>
            </h3>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 pt-2">
              <div className="p-3 rounded-lg bg-surface border border-edge text-center">
                <div className="flex items-center justify-center space-x-1 text-xs font-bold text-ink-secondary mb-1">
                  <Headphones className="w-3.5 h-3.5 text-brand" />
                  <span>Listening</span>
                </div>
                <div className="text-2xl zim-num font-bold text-ink">{scores.listening_band ?? "Chưa đánh giá"}</div>
                <div className="text-xs text-ink-muted">{scores.raw_scores?.listening || "Đã đánh giá"}</div>
              </div>

              <div className="p-3 rounded-lg bg-surface border border-edge text-center">
                <div className="flex items-center justify-center space-x-1 text-xs font-bold text-ink-secondary mb-1">
                  <BookOpen className="w-3.5 h-3.5 text-teal" />
                  <span>Reading</span>
                </div>
                <div className="text-2xl zim-num font-bold text-ink">{scores.reading_band ?? "Chưa đánh giá"}</div>
                <div className="text-xs text-ink-muted">{scores.raw_scores?.reading || "Đã đánh giá"}</div>
              </div>

              <div className="p-3 rounded-lg bg-surface border border-edge text-center">
                <div className="flex items-center justify-center space-x-1 text-xs font-bold text-ink-secondary mb-1">
                  <Edit3 className="w-3.5 h-3.5 text-brand" />
                  <span>Writing</span>
                </div>
                <div className="text-2xl zim-num font-bold text-ink">{scores.writing_band ?? "Chưa đánh giá"}</div>
                <div className="text-xs text-ink-muted">Task 2 Rubric</div>
              </div>

              <div className="p-3 rounded-lg bg-surface border border-edge text-center">
                <div className="flex items-center justify-center space-x-1 text-xs font-bold text-ink-secondary mb-1">
                  <Mic className="w-3.5 h-3.5 text-warm" />
                  <span>Speaking</span>
                </div>
                <div
                  className={`zim-num font-bold mt-1 ${
                    isSpeakingAssessed ? "text-2xl text-ink" : "text-warm text-xs py-1"
                  }`}
                >
                  {isSpeakingAssessed ? scores.speaking_band : "NOT ASSESSED"}
                </div>
                <div className="text-xs text-ink-muted">
                  {isSpeakingAssessed ? "Đã ghi âm" : "Chưa cấp quyền mic"}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* SPEAKING NOT ASSESSED NOTICE */}
        {!isSpeakingAssessed && (
          <div className="p-4 rounded-xl bg-warm-soft border border-edge-strong text-ink flex items-start space-x-3">
            <MicOff className="w-5 h-5 text-warm flex-shrink-0 mt-0.5" />
            <div className="text-xs leading-relaxed text-ink-secondary">
              <strong className="block text-sm font-bold text-warm">
                Lưu ý: Kỹ năng Speaking ghi nhận trạng thái NOT ASSESSED
              </strong>
              Do bài kiểm tra chưa có bản ghi âm giọng nói, hệ thống giữ nguyên trạng thái chưa đánh giá để đảm bảo tính khách quan. Khi đăng ký học, giảng viên ZIM sẽ kiểm tra nói trực tiếp 1-1 cùng bạn.
            </div>
          </div>
        )}

        {/* WRITING 4-CRITERIA RUBRIC BREAKDOWN */}
        <div className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-edge">
            <h3 className="text-lg font-bold text-ink flex items-center space-x-2">
              <Edit3 className="w-5 h-5 text-brand" />
              <span>Phân Tích Chi Tiết Bài Viết (IELTS Writing Criteria)</span>
            </h3>
            <span className="zim-num text-xs font-semibold px-2.5 py-1 rounded-md bg-brand-soft text-brand border border-edge-strong">
              Band {scores.writing_band ?? "5.0"}
            </span>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            {[
              {
                label: "Task Response / Achievement",
                band: writingCriteria.task_response?.band ?? scores.writing_band ?? "—",
                feedback:
                  writingCriteria.task_response?.feedback ||
                  "Phản hồi đúng trọng tâm đề bài; cần mở rộng dẫn chứng học thuật để tăng sức thuyết phục.",
              },
              {
                label: "Coherence & Cohesion",
                band: writingCriteria.coherence_cohesion?.band ?? scores.writing_band ?? "—",
                feedback:
                  writingCriteria.coherence_cohesion?.feedback ||
                  "Bố cục rõ ràng; nên đa dạng hóa từ nối và cách chuyển ý tự nhiên.",
              },
              {
                label: "Lexical Resource",
                band: writingCriteria.lexical_resource?.band ?? scores.writing_band ?? "—",
                feedback:
                  writingCriteria.lexical_resource?.feedback ||
                  "Vốn từ diễn đạt hợp lý; cần trau dồi thêm collocations học thuật theo chủ điểm.",
              },
              {
                label: "Grammatical Range & Accuracy",
                band: writingCriteria.grammatical_range_accuracy?.band ?? scores.writing_band ?? "—",
                feedback:
                  writingCriteria.grammatical_range_accuracy?.feedback ||
                  "Cần chú ý kiểm soát lỗi cấu trúc câu ghép phức và chia thì động từ.",
              },
            ].map((crit, cIdx) => (
              <div
                key={cIdx}
                className="p-4 rounded-lg bg-surface border border-edge space-y-1.5"
              >
                <div className="flex items-center justify-between text-xs font-bold">
                  <span className="text-ink">{crit.label}</span>
                  <span className="px-2 py-0.5 rounded bg-brand-soft text-brand zim-num">
                    Band {crit.band}
                  </span>
                </div>
                <p className="text-xs text-ink-secondary leading-relaxed">{crit.feedback}</p>
              </div>
            ))}
          </div>
        </div>

        {/* AI COURSE RECOMMENDATION */}
        {aiConsultationValid ? (
          <div
            data-testid="ai-consultation-result"
            className="bg-surface-elevated rounded-xl p-6 sm:p-8 text-ink border border-edge-strong space-y-6"
          >
            <div className="flex items-center space-x-2 text-xs font-semibold text-teal">
              <Sparkles className="w-4 h-4" />
              <span>Đề Xuất Lộ Trình Học Tập Cá Nhân Hóa</span>
            </div>

            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-6 border-b border-edge">
              <div>
                <span className="zim-num text-xs font-semibold px-2.5 py-1 rounded bg-brand-soft text-brand border border-edge-strong">
                  Mục tiêu đề xuất: Band {bestFitCourse.target_band_range || bestFitCourse.target_band || "6.5"}
                </span>
                <h2 className="text-2xl sm:text-3xl font-bold text-ink mt-2">
                  {bestFitCourse.title}
                </h2>
                <p className="text-xs text-ink-secondary mt-1">
                  Thời lượng: <span className="zim-num">{bestFitCourse.duration_weeks || 12}</span> tuần • Đầu vào phù hợp: Band{" "}
                  <span className="zim-num">{bestFitCourse.entry_band_range || "5.0-5.5"}</span>
                </p>
              </div>

              <ActionButton
                href={`/courses/${bestFitCourse.slug || "ielts-upper-intermediate-65"}`}
                variant="primary"
                size="md"
              >
                <span>Xem chi tiết khóa học</span>
                <ArrowRight className="w-4 h-4 zim-icon-shift" />
              </ActionButton>
            </div>

            <div className="p-4 rounded-lg bg-surface border border-edge text-xs sm:text-sm text-ink-secondary leading-relaxed">
              <strong className="block font-bold text-ink mb-1">Nhận định & Tư vấn Lộ trình:</strong>
              {explanationVi}
            </div>

            {/* Official Hybrid Pricing */}
            <div className="pt-2">
              <div className="p-5 rounded-xl bg-surface border border-brand space-y-3 relative overflow-hidden">
                <div className="inline-block px-2.5 py-0.5 bg-brand-solid text-brand-fg text-xs font-semibold rounded">
                  Lớp Hybrid Chuẩn ZIM WEB
                </div>
                <div>
                  <span className="text-xs font-bold text-brand block">Lớp Hybrid (Giảng viên + AI • Tối đa 8 HV/lớp)</span>
                  <div className="text-2xl zim-num font-bold text-ink mt-1">
                    {(bestFitCourse.base_price_hybrid || 8490000).toLocaleString("vi-VN")} đ
                  </div>
                </div>
                <ul className="text-xs text-ink-secondary space-y-1.5">
                  <li className="flex items-center space-x-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-teal flex-shrink-0" />
                    <span>Lớp học trực tuyến định kỳ cùng Giảng viên chuyên môn (tối đa 8 học viên/lớp)</span>
                  </li>
                  <li className="flex items-center space-x-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-teal flex-shrink-0" />
                    <span>Giảng viên chấm chữa trực tiếp bài Viết & Nói theo 4 tiêu chí IELTS</span>
                  </li>
                  <li className="flex items-center space-x-1.5">
                    <CheckCircle2 className="w-3.5 h-3.5 text-teal flex-shrink-0" />
                    <span>Trợ lý học tập AI 24/7 theo dõi tiến độ & Sổ tay lỗi sai cá nhân</span>
                  </li>
                </ul>
              </div>
            </div>
          </div>
        ) : (
          <div
            data-testid="ai-consultation-error"
            className="p-6 rounded-xl bg-danger-soft border border-edge-strong text-ink space-y-2"
          >
            <div className="flex items-center gap-2 font-bold text-sm text-danger">
              <AlertTriangle className="w-5 h-5 shrink-0" />
              <span>Hệ thống tư vấn lộ trình AI chưa hoàn tất phân tích</span>
            </div>
            <p className="text-xs text-ink-secondary leading-relaxed">
              Kết quả điểm chẩn đoán đã được ghi nhận, tuy nhiên phần tư vấn lộ trình AI tạm thời bị gián đoạn. Hệ thống không tự tạo nội dung thay thế để đảm bảo tính trung thực chuyên môn.
            </p>
          </div>
        )}

        {/* BOTTOM CLAIM / CONVERSION CALLOUT */}
        <div className="p-6 rounded-xl bg-footer border border-footer-edge text-white flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div className="space-y-1">
            <span className="text-xs font-semibold px-2.5 py-0.5 rounded bg-white/15 text-white inline-block mb-1">
              Ưu đãi thành viên mới <span className="zim-num">10%</span>
            </span>
            <h3 className="text-lg sm:text-xl font-bold text-white">Lưu kết quả chẩn đoán vào hồ sơ học tập</h3>
            <p className="text-xs text-white/80">
              Đăng ký tài khoản để gắn kết quả vào lộ trình cá nhân và nhận ưu đãi <span className="zim-num">10%</span> học phí theo điều kiện chương trình.
            </p>
          </div>

          <Link
            href={registerHref}
            data-testid="results-claim-cta"
            className="zim-action px-5 py-3 bg-surface-elevated hover:bg-surface text-ink font-bold text-xs sm:text-sm rounded-lg flex items-center justify-center space-x-1.5 flex-shrink-0 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
          >
            <span>Đăng ký và lưu kết quả</span>
            <ArrowRight className="w-4 h-4" />
          </Link>
        </div>
      </main>
    </div>
  );
}

export default function PlacementResultsPage() {
  return (
    <React.Suspense
      fallback={
        <div className="min-h-screen bg-canvas text-ink flex items-center justify-center p-6 text-center">
          <div className="space-y-4">
            <div className="w-10 h-10 border-3 border-brand border-t-transparent rounded-full animate-spin mx-auto" />
            <p className="text-sm font-bold text-ink">Đang chuẩn bị báo cáo kết quả...</p>
          </div>
        </div>
      }
    >
      <PlacementResultsContent />
    </React.Suspense>
  );
}

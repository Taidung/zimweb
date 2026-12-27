"use client";

import React from "react";
import { GraduationCap, CheckCircle2, MessageSquare } from "lucide-react";
import { SectionWaveBackdrop } from "@/components/ui/SectionWaveBackdrop";

export default function TeacherSection() {
  const commitments = [
    {
      title: "Học liệu tham chiếu rõ nguồn gốc",
      desc: "Bài học, câu hỏi và hướng dẫn làm bài được đối chiếu từ giáo trình IELTS học thuật đã kiểm định.",
    },
    {
      title: "Tôn trọng tuyệt đối vai trò giảng viên",
      desc: "Giảng viên toàn quyền quyết định giáo án lớp, điểm số chính thức và nhận xét chuyên môn cho học viên.",
    },
    {
      title: "Sĩ số lớp nhỏ, theo sát từng cá nhân",
      desc: "Mỗi lớp trực tuyến giới hạn tối đa 8 học viên để đảm bảo thời lượng tương tác và sửa bài trực tiếp.",
    },
  ];

  const facultyDivisions = [
    {
      code: "BAN CHUYÊN MÔN 01",
      name: "Giảng viên Học thuật Writing & Reading",
      focus:
        "Hướng dẫn phân tích đề bài, lập dàn ý học thuật cho Task 1 & Task 2, bóc tách cấu trúc văn bản dài và trực tiếp chấm sửa từng bài viết theo 4 tiêu chí IELTS.",
      responsibility: "Chấm bài luận định kỳ • Yêu cầu viết lại kèm hướng dẫn • Kèm cặp tư duy lập luận",
    },
    {
      code: "BAN CHUYÊN MÔN 02",
      name: "Giảng viên Phản xạ Speaking & Listening",
      focus:
        "Tổ chức thực hành vấn đáp Part 1–3 trực tuyến, chỉnh sửa phát âm, trọng âm câu, cách mở rộng ý tự nhiên và chiến thuật nghe bắt mạch bài giảng học thuật.",
      responsibility: "Thực hành đối thoại trực tiếp • Sửa phát âm & diễn đạt • Định hướng chiến thuật phòng thi",
    },
  ];

  return (
    <section
      id="giang-vien"
      className="relative overflow-hidden py-16 lg:py-22 border-b border-blue-100/80 dark:border-slate-800 transition-colors motion-reduce:transition-none"
    >
      <SectionWaveBackdrop variant="faculty" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        {/* Institutional Split Header */}
        <div className="grid lg:grid-cols-12 gap-8 items-start">
          <div className="lg:col-span-5 space-y-3">
            <div className="text-xs font-semibold text-teal">
              Chuẩn mực Giảng dạy & Học vụ
            </div>
            <h2 className="text-2xl sm:text-3xl lg:text-[2.15rem] font-bold text-ink tracking-[-0.02em] leading-[1.2]">
              Đặt chất lượng sư phạm và tính trung thực học thuật làm gốc
            </h2>
            <p className="text-sm sm:text-base text-ink-secondary leading-relaxed">
              ZIM WEB không đưa ra cam kết điểm số phóng đại. Mọi lộ trình đều dựa trên năng lực đầu vào thực tế và sự đồng hành sát sao của đội ngũ giảng viên.
            </p>
          </div>

          <div className="lg:col-span-7 divide-y divide-edge border-y border-edge">
            {commitments.map((c) => (
              <div key={c.title} className="py-4 flex flex-col sm:flex-row sm:items-baseline gap-1 sm:gap-6">
                <h3 className="sm:w-60 shrink-0 font-bold text-sm text-ink">{c.title}</h3>
                <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">{c.desc}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Faculty Divisions */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {facultyDivisions.map((item) => (
            <article
              key={item.name}
              className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong flex flex-col justify-between space-y-5"
            >
              <div className="space-y-3">
                <div className="flex items-center justify-between gap-4 pb-3 border-b border-edge">
                  <div>
                    <span className="zim-num text-xs font-semibold text-teal block">
                      {item.code}
                    </span>
                    <h3 className="text-lg sm:text-xl font-bold text-ink tracking-[-0.015em] mt-0.5">
                      {item.name}
                    </h3>
                  </div>
                  <GraduationCap className="w-5 h-5 text-ink-muted shrink-0" />
                </div>

                <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                  {item.focus}
                </p>
              </div>

              <div className="pt-3 border-t border-edge flex items-center justify-between gap-2 text-xs flex-wrap">
                <span className="flex items-center gap-1.5 text-teal font-semibold">
                  <CheckCircle2 className="w-4 h-4 shrink-0" />
                  <span>{item.responsibility}</span>
                </span>
                <span className="flex items-center gap-1 text-ink-muted font-medium">
                  <MessageSquare className="w-3.5 h-3.5" />
                  <span>Lớp tối đa <span className="zim-num">8</span> HV</span>
                </span>
              </div>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

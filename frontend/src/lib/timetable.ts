const DAY_LABELS: Record<string, string> = {
  MONDAY: "Thứ Hai",
  TUESDAY: "Thứ Ba",
  WEDNESDAY: "Thứ Tư",
  THURSDAY: "Thứ Năm",
  FRIDAY: "Thứ Sáu",
  SATURDAY: "Thứ Bảy",
  SUNDAY: "Chủ Nhật",
};

/** Class timetable as Vietnamese text, e.g. "Thứ Hai • Thứ Tư (19:00–21:00)". */
export function formatTimetable(timetable: any, fallback = "Chưa có lịch"): string {
  if (typeof timetable === "string" && timetable.trim()) return timetable;
  const days = Array.isArray(timetable?.days) ? timetable.days : [];
  if (days.length === 0) return fallback;
  const names = days.map((d: string) => DAY_LABELS[String(d).toUpperCase()] || d).join(" • ");
  return timetable.time ? `${names} (${String(timetable.time).replace("-", "–")})` : names;
}

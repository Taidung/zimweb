"""User-facing citation sanitizer for ZIM WEB AI agents & tutor responses.

Enforces the strict policy that internal PDF filenames, book editions, page numbers,
and raw source markers are NEVER exposed in user-facing replies or UI text, while
preserving backend audit metadata (`cited_sources`, `metadata["citations"]`).
"""

from __future__ import annotations

import re

_PDF_PAREN_OR_BRACKET_RE = re.compile(
    r"[\(\[][^)\]]*?(?:\.pdf\b|Masterclass\s+8\.5|Speaking\s+Master\s+Plan|Roche\s+Marc|check\s+data)[^)\]]*[\)\]]",
    re.IGNORECASE,
)
_PAGE_PAREN_OR_BRACKET_RE = re.compile(
    r"[\(\[]\s*(?:trang|tr\.?|page|p\.?)\s*\d+(?:\s*[-–]\s*\d+)?\s*[\)\]]",
    re.IGNORECASE,
)
_SOURCE_BRACKET_RE = re.compile(
    r"\[\s*(?:Nguồn|Trích\s*dẫn|Source|Ref|Học\s*liệu)\s*:[^\]]*\]",
    re.IGNORECASE,
)
_PREFIX_DOC_RE = re.compile(
    r"^\s*(?:Dựa\s+trên|Theo)\s+(?:tài\s+liệu|giáo\s+trình|học\s+liệu)\b[^:\n]*:\s*",
    re.IGNORECASE | re.MULTILINE,
)
_INLINE_PDF_RE = re.compile(
    r"\*?[A-Za-z0-9][A-Za-z0-9_\-\.\s\(\)]{1,90}\.pdf\*?",
    re.IGNORECASE,
)
_INLINE_PAGE_RE = re.compile(
    r",?\s*(?:trang|tr\.?)\s*\d+(?:\s*[-–]\s*\d+)?\b",
    re.IGNORECASE,
)
_DIRECT_FALLBACK_NOTE_RE = re.compile(
    r"\(Lưu\s+ý:\s*Hệ\s+thống\s+đang\s+sử\s+dụng\s+trích\s+xuất\s+trực\s+tiếp[^)]*\)\.?",
    re.IGNORECASE,
)
_CHECK_DATA_RE = re.compile(r"\(\s*check\s+data\s*\)", re.IGNORECASE)


def strip_user_facing_citations(text: str) -> str:
    """Remove any internal PDF filenames, book/page citations, or debug notes from user-facing text."""
    if not text:
        return ""
    out = text
    out = _PREFIX_DOC_RE.sub("", out)
    out = _DIRECT_FALLBACK_NOTE_RE.sub("", out)
    out = _CHECK_DATA_RE.sub("", out)
    out = _PDF_PAREN_OR_BRACKET_RE.sub("", out)
    out = _PAGE_PAREN_OR_BRACKET_RE.sub("", out)
    out = _SOURCE_BRACKET_RE.sub("", out)
    out = _INLINE_PDF_RE.sub("tài liệu chuẩn", out)
    out = _INLINE_PAGE_RE.sub("", out)
    out = re.sub(r"\(\s*\)", "", out)
    out = re.sub(r"\[\s*\]", "", out)
    out = re.sub(r"[ \t]+([,.;:!?])", r"\1", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    out = re.sub(r"\n{3,}", "\n\n", out)
    return out.strip()

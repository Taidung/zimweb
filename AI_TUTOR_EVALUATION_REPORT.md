# ZIM WEB — AI TUTOR EVALUATION REPORT (MISSION 09)

**Project:** ZIM WEB  
**Date:** 2026-11-25  
**Scope:** 4-Skill AI Tutor (`evaluate_speaking`, `evaluate_writing`, `explain_question`, `process_consultation_message`)  
**Status:** **`VERIFIED` (Deterministic & Local RAG)** / **`PARTIALLY VERIFIED` (Live Gemini Free Tier subject to RPM/RPD quota)**

---

## 1. SPEAKING EVALUATION (`evaluate_speaking`)
- **Criteria Separated:** Fluency & Coherence (`fc_score`), Lexical Resource (`lr_score`), Grammatical Range & Accuracy (`gra_score`), and Pronunciation (`NOT_ASSESSED` strictly enforced when no audio pipeline is active).
- **Observable Evidence Checks:** Word count, discourse markers, hesitation fillers (`um`, `uh`, `er`, `you know`), word repetition (`>= 4` occurrences), topic keyword overlap (off-topic detection), and transcript-grounded grammar patterns (`when I visit`, `he don't`, `I am agree`).
- **Transcript-Grounded Upgrades:** `vocabulary_upgrades` maps actual phrases present in the student's response (`very good`, `very interesting`, `I like`) rather than static templates.
- **Transparency:** `disclaimer` explicitly states AI scores are self-study estimates, not official IELTS certified results.

## 2. READING & LISTENING EXPLAINER (`explain_question`)
- **Evidence Extraction:** Extracts matching sentences from `context_passage` / transcript using `correct_answer` and `question_text` keywords.
- **Insufficient Evidence Guard:** When `context_passage` is missing/empty, `passage_evidence=None` and `core_explanation` explicitly notifies the learner without inventing quotations.
- **Distractor & Strategy Separation:** `recommended_strategy` preserves `Quy tắc vàng` while distinguishing Listening (prediction + self-correction traps) from Reading (anchor keywords + paraphrase verification).

## 3. WRITING EVALUATION (`evaluate_writing`)
- **Task Separation:** Task 1 (`min_words=150`, checks for mandatory `Overview`) vs. Task 2 (`min_words=250`, checks for concrete examples).
- **Grammar & Repetition Detection:** Detects repetitive content words (`>= 4` times), personal pronoun overuse (`I think`, `In my opinion`), short fragments (`< 7` words), and explicit grammar errors (`I am agree`, `informations`, `more better`).

## 4. EVALUATION LIMITATIONS
- Heuristic/rubric scoring in `tutor_service.py` is deterministic and transparent for self-study feedback; it is **not** a calibrated official IELTS examiner score.
- Pronunciation remains `NOT_ASSESSED` until a real audio/phonological pipeline is enabled.

# ZIM WEB — 12-WEEK LONGITUDINAL SYNTHETIC DATASET SPECIFICATION
## Pilot Scale: 16 Students · 2 Classes · 12 Weeks · 192 Assessment Slots · 768 Skill Results

**Project:** ZIM WEB  
**Version:** 1.0 (Mission ZIM-3R-12W)  
**Status:** FULLY GENERATED, VERIFIED & DEPLOYED IN SUPABASE CLOUD  
**Target Database:** Supabase Cloud (`nyljdgkmmfuthfioyscx`, PostgreSQL 17.12 GA)  
**Date:** 2026-11-23  

---

## 1. PURPOSE & DESIGN PRINCIPLES

The 12-week longitudinal synthetic dataset enables realistic full-cycle simulation of the ZIM WEB learning ecosystem prior to real student onboarding. 

### Core Design Principles:
1. **Realistic Non-Linearity:** Avoids linear score increases; models real learner plateaus, regressions, attendance gaps, and intervention recoveries.
2. **Strict Volume Accounting:** Every single weekly assessment slot is explicitly represented.
3. **Explicit Missing Status (Zero Fabrication):** When a student misses an assessment (e.g. absence or leave), the system records `status = 'MISSING'` or `'NOT_ATTEMPTED'` with documented reasons rather than fabricating a fake grade.
4. **Reproducibility & Safety:** Uses fixed random seed `20261123`, deterministic UUID5 hashing, and explicit synthetic tags (`is_synthetic = True`), strictly isolating test records from any real user accounts.

---

## 2. THE 16 LEARNER ARCHETYPES

| # | Student Name | Cohort | Archetype | Initial Band | Target Band | Exam Date | Key Behavioral Dynamics |
| :-: | :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | Nguyen Van An | Class A | `BALANCED_CONSISTENT` | 5.0 | 6.5 | 2027-03-15 | Steady progress across all 4 skills; consistent homework completion. |
| **2** | Tran Thi Bich | Class A | `STRONG_READING_WEAK_WRITING` | 5.5 | 6.5 | 2027-02-28 | Reading starts high (6.5); Writing slowly climbs 5.0 $\to$ 6.0 with grammar drills. |
| **3** | Le Hoang Cuong | Class A | `STRONG_LISTENING_WEAK_SPEAKING`| 5.0 | 6.5 | 2027-03-30 | Listening starts high (6.5); Speaking starts at 4.5/5.0 and improves via PPF drills. |
| **4** | Pham Minh Duc | Class A | `WEAK_GRAMMAR_VOCAB` | 5.0 | 6.5 | 2027-03-10 | Run-on sentences and preposition errors; gradual grammar mastery. |
| **5** | Vu Thu Giang | Class A | `IRREGULAR_ATTENDANCE` | 5.5 | 6.5 | 2027-02-28 | Misses Weeks 4 and 9 explicitly (`ABSENT`, `MISSING_ASSESSMENT`). |
| **6** | Dang Quoc Huy | Class A | `HIGH_VOLUME_LOW_EFFICIENCY` | 5.0 | 6.5 | 2027-03-20 | High study hours (18h/week) with score plateau; teacher intervention in Week 6 caps hours. |
| **7** | Bui My Linh | Class A | `FAST_LEARNER_LIMITED_TIME` | 5.5 | 6.5 | 2027-01-31 | High efficiency, only 6h/week, rapid climb to Band 6.5 by Week 8. |
| **8** | Doan Nhat Nam | Class A | `APPROACHING_EXAM_DATE` | 5.0 | 6.5 | 2027-02-05 | Exam in Week 10! AI Academic Advisor triggers urgent pre-exam mock rotation. |
| **9** | Ngo Bao Oanh | Class B | `REPEATED_MISTAKES` | 5.5 | 6.5 | 2027-03-25 | Persistent subject-verb agreement errors; teacher assigns targeted ZIM Grammar drills. |
| **10** | Hoang Phuc | Class B | `IMPROVING_W_DECLINING_R` | 5.0 | 6.5 | 2027-03-12 | Writing improves 5.0 $\to$ 6.0, but Reading temporarily slips 6.0 $\to$ 5.0 due to neglected practice. |
| **11** | Dinh Van Quan | Class B | `NEEDS_MORE_SPEAKING` | 5.5 | 6.5 | 2027-02-20 | Strong passive skills (L: 6.5, R: 6.5); Speaking boosted through AI speaking sessions. |
| **12** | Truong Ngoc Son | Class B | `FREQUENT_EXERCISE_ABANDONMENT`| 5.0 | 6.5 | 2027-03-31 | Abandons drills in Weeks 3, 5, 8; slower progress, reaches Band 6.0. |
| **13** | Phan Thi Thanh | Class B | `HIGH_DRILL_POOR_EXAM_PACING` | 5.5 | 6.5 | 2027-03-05 | High drill accuracy, timed test anxiety; stabilized with timed exam simulations. |
| **14** | Cao Xuan Tung | Class B | `RESPONDS_WELL_TO_INTERVENTION`| 5.0 | 6.5 | 2027-03-18 | Stagnant at 5.0 in W1–3; Teacher Beatrice intervenes in W4 $\to$ scores jump to 5.5 $\to$ 6.0. |
| **15** | Vo Hoang Uyen | Class B | `TEMPORARILY_INACTIVE` | 5.5 | 6.5 | 2027-03-28 | Approved sabbatical leave in Weeks 6 and 7 (`EXCUSED`, `NOT_ATTEMPTED_EXCUSED`). |
| **16** | Nguyen Khanh Vy | Class B | `UNEVEN_SKILL_PERFORMANCE` | 5.5 | 6.5 | 2027-02-25 | Volatile skill performance (W: 6.5, R: 5.5, fluctuating L/S). |

---

## 3. EMPIRICAL DATASET METRICS SUMMARY

| Metric Description | Target Specification | Actual Verified Count in Supabase Cloud | Audit Status |
| :--- | :---: | :---: | :---: |
| **Student Profiles** | 16 | **16 (Pilot Cohort)** | `VERIFIED / PASS` |
| **Class Groups** | 2 | **2 (Class A & B)** | `VERIFIED / PASS` |
| **Class Rosters** | 16 memberships | **16 memberships (8 in A, 8 in B)** | `VERIFIED / PASS` |
| **Diagnostic Placement Tests** | 16 | **16 records** | `VERIFIED / PASS` |
| **Milestone Assignments** | 24 (12w × 2 classes) | **24 assignments** | `VERIFIED / PASS` |
| **Total Assessment Slots** | 192 (16 students × 12w) | **192 records** | `VERIFIED / PASS` |
| **- Completed / Graded Assessments** | ~188 | **188 records** | `VERIFIED / PASS` |
| **- Explicitly Missed / Leave Slots** | ~4 | **4 records (Students 5 & 15)** | `VERIFIED / PASS` |
| **4-Skill Level Records** | 768 (192 slots × 4 skills) | **768 records** (192 L, 192 R, 192 W, 192 S) | `VERIFIED / PASS` |
| **Class Attendance Sessions** | 576 (16 × 12 × 3) | **576 records** | `VERIFIED / PASS` |
| **Granular Learning Events** | >500 | **771 events** | `VERIFIED / PASS` |
| **Weekly Teacher Reports** | 24 (2 classes × 12w) | **24 reports** | `VERIFIED / PASS` |
| **Audited Teacher Interventions** | $\ge 5$ | **5 audited interventions** | `VERIFIED / PASS` |

---

## 4. REPRODUCIBILITY & OPERATIONAL CLI COMMANDS

### Generate Dataset:
```bash
python scratch/generate_12w_simulation.py
```

### Validate Dataset Integrity:
```bash
python scratch/validate_12w_dataset.py
```

### Safe Reset (Synthetic Records Only):
```bash
python scratch/reset_12w_simulation.py
```

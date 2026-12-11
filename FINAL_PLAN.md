# Final Project Plan: Advanced Econometrics course project

**Authors:** Pavle Bliadze, Nika Chaduneli
**Deadline:** 11:59 pm, 11 December 2026 (−20% for each day late)
**Status:** the paper, do-file and data are drafted. The remaining work is to **run the do-file in Stata, reconcile the numbers and submit** (Section 6).

---

## 1. Research question (final)
> **How is having relatives abroad associated with willingness to migrate temporarily from Georgia?**

The question is about association, not causation.

**Hypotheses:**
- H1: relatives abroad are associated with greater willingness to leave. The sign could go either way: networks lower the cost of moving, while a household that already has a migrant has already diversified its risk.
- H2: willingness falls with age.
- H3: part of the association overlaps with economic and financial channels such as remittances.

## 2. Data
- **Source:** CRRC Caucasus Barometer 2024, Georgia. File: `data/raw/CB_2024_Georgia_dataset.dta` (never modify it).
- **Link to submit:** https://caucasusbarometer.org/downloads/attachments/3f922be98eb45abb260673bc7f349a7f
- **Sample:** N = 1,509. The analysis sample is **1,424** respondents: 1,509 → 1,480 (valid outcome) → 1,478 (valid `FAMCLAB`) → 1,464 (valid employment) → 1,424 (valid economic situation).
- **Survey design:** CRRC's recommended setting, with every model estimated on the analysis sample as a subpopulation:
  ```stata
  svyset PSU [pweight=INDWT], strata(SUBSTRATUM) fpc(NPSUSS) singleunit(certainty) ///
         || ID, fpc(NHHPSU) || _n, fpc(NADHH)
  svy, subpop(insample): ...
  ```

| Variable | Coding |
|---|---|
| `mig` (dependent variable) | `MIGSHRT`: 1 yes, 0 no. DK (−1) and refusal (−2) → missing |
| `fam` (key regressor) | `FAMCLAB`: 1 yes, 0 no. −1/−2 → missing |
| `age10` | `(RESPAGE − 45)/10`, entered with its square |
| `female` | `RESPSEX == 2` |
| `edu` | `RESPEDU` 1–4 / 5 / 6–8 ("some higher or more") |
| `settype` | `SETTYPE`: capital / other urban / rural |
| `minority` | `ETHNIC != 3`. Code 999 ("other ethnicity") is a real category |
| `employed` | `EMPLSIT_1` 5–6 = 1; 1–4 and 7 = 0; −1/−2/−3 → missing |
| `econ` | `ECONSTN` 1 / 2 / 3 / 4–5 pooled; −1/−2 → missing |
| `hhsize` | `HHSIZE`, continuous |
| `remit` (robustness only) | `INCSOUAB`: 1/0 |
| `eng` (robustness only) | `KNOWENG`: none / beginner / intermediate or advanced; DK → missing |

## 3. Methods (decisions taken)
- **Main model:** survey-weighted logit (pseudo-ML) with linearized standard errors. Report **average marginal effects** (`margins, dydx(*)`).
- **Tests:** design-adjusted Wald tests: `fam`, age², education, settlement, the economic situation, and the employment + economic block.
- **Comparisons and robustness (Table 3):**
  - a reduced model without employment and economic controls (same sample);
  - survey probit;
  - survey LPM;
  - unweighted logit with PSU-clustered SEs;
  - adding `remit` (common sample N = 1,418);
  - adding `eng` (common sample N = 1,371).
- **Heterogeneity:** an exploratory `fam × minority` interaction. The minority-without-relative cell is only 40 respondents.
- **Unweighted diagnostics, labelled as such:**
  - an LR vs Wald comparison (footnote);
  - linktest;
  - classification against the majority baseline;
  - AUC;
  - pseudo-R².
- **Not used:** the three-category migration outcome, ordered or multinomial models of it, the Brant test, IIA tests, count, Tobit and Heckman models.

## 4. Deliverables and files
| File | Role |
|---|---|
| `paper/Bliadze_Chaduneli_CB2024_migration.docx` | **The paper to submit.** Sections: Introduction, Data, Methodology, Results, Robustness and heterogeneity, Conclusion, References; Tables 1–3, Figure 1 |
| `code/project.do` | **The do-file to submit.** It reproduces every table and figure in Stata, writing to `output/table1-3.rtf`, `output/fig1.png` and `output/project_log.log` |
| `data/raw/CB_2024_Georgia_dataset.dta` + link | **The data to submit** |
| `code/replicate.py` | A Python mirror of the do-file, which produced the paper's numbers on this machine (no Stata here). It writes `output/results.json` and `output/tables.md` |
| `code/build_paper.js` | Builds the .docx from `output/results.json`, so no number is typed by hand |

## 5. Headline results (from `code/replicate.py`; must be confirmed in Stata)
- **AME of a relative abroad: +20.2 pp** (95% CI 13.8 to 26.7).
  - Stable across reduced / probit / LPM / unweighted / + English: 19.1 to 20.4 pp.
  - Falls to 18.0 pp when remittances are added.
- **Age:** −11.0 pp per decade.
- **Secondary technical education:** +14.5 pp.
- **Rural vs capital:** −11.5 pp.
- **Not significant:** the economic + employment block (p = 0.24).
- **Exploratory:** 16.3 pp among ethnic Georgians vs 52.5 pp among minorities.

## 6. Remaining steps (in this order)
1. **Run `code/project.do` in Stata 17 or newer.**
   - Change `global root` at the top to the project folder.
   - It needs the internet once, for `ssc install estout`.
   - The do-file is **untested**: fix any syntax errors that come up.
2. **Reconcile.** Compare the Stata log and `output/table*.rtf` with `output/tables.md`.
   - **Point estimates (coefficients, AMEs) should match exactly.**
   - Standard errors should also match closely: the Python mirror now applies the same two-stage finite population correction as Stata. Small differences in the last digit are possible.
   - If any number in the paper differs, edit it in the .docx to the Stata value. **Stata is the official source.**
3. **Open the .docx in Word.** Check that it is **at most 10 pages** (confirmed in Word: 6 pages), with 11 pt font and single spacing, and that the tables look right.
4. **Proofread.** Read the paper once. If the do-file output differs from the paper in any table, replace the table with the `.rtf` version.
5. **Submit by about 23:00:**
   - the .docx;
   - `project.do`;
   - the data link (or the .dta).

## 7. Rubric checklist (20 points)
| Item | Pts | Where it is covered |
|---|---|---|
| Writing, format, references | 2 | ≤ 10 pages, 11 pt, author-year citations, all 12 references checked against the web |
| RQ stated and motivated | 2 | §1: RQ sentence, competing theories, H1–H3 |
| Methods and data motivated | 2 | §2–3: why logit, survey pseudo-ML, AMEs, variable definitions |
| Cleaning | 2 | §2: special codes, sample flow; do-file section 2 with `assert` and `tab, missing` |
| Descriptive statistics | 2 | Table 1, panels A and B; weighted vs unweighted; DK share; code 999 |
| Estimation and reporting | 4 | Tables 2–3, Figure 1, Wald tests, diagnostics, footnote |
| Conclusion and limitations | 2 | §6: answer to the RQ plus six limitations |
| Do-file | 4 | `code/project.do`: sections mirror the paper, commented, one `global root`, log |

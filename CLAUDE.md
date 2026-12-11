# CLAUDE.md: Advanced Econometrics course project (ISET MA)

## What this project is
An empirical paper plus a Stata do-file for the Advanced Econometrics course. It is worth 20 of 100 course points.
**Deadline: 11:59 pm, 2026-12-11. Each day late costs 20%.** Finishing on time comes before adding methods.

## Sources of truth (in priority order)
1. `FINAL_PLAN.md`: the user's final plan. Follow it; do not re-argue the decisions in it.
2. `REQUIREMENTS.md`: course rules, grading rubric, deliverables, verified data facts (Section 6).
3. `MODEL_DISCUSSION.md`: the advisers' recommended options. Treat it as input, not as decisions.
4. `Course Project guidelines.pdf` and `Ad Econometrics Syllabus 2026 MT2.pdf`: the original documents.

## Deliverables (all three are required)
- **Word (.docx) paper:**
  - **at most 10 pages, counting references, tables and figures**;
  - 11 pt font, single spacing;
  - numbered and titled tables and figures, each with a notes line;
  - consistent citation style.
- **Stata do-file** that runs **from start to finish in a fresh session** and produces **every** number, table and figure in the paper.
- **The dataset**, or a link to it: `data/raw/CB_2024_Georgia_dataset.dta`, from https://caucasusbarometer.org/downloads/attachments/3f922be98eb45abb260673bc7f349a7f.

## Rules that must never be broken
- **Never modify or overwrite `data/raw/`.** Save cleaned data under a new name, e.g. `data/clean/`.
- **Use only course methods:**
  - cross-sectional MLE: logit/probit, mlogit/clogit/mixed logit, oprobit/ologit, poisson/nbreg, truncreg/tobit, heckman;
  - MLE tests and marginal effects;
  - OLS/LPM only as a comparison, never as the main model.
- **No causal language:** the data are a single cross-section, so findings are associations. Every paper must state its limitations.
- **Every number in the paper must come from the do-file output.** Never type numbers by hand or reuse the preliminary Python numbers from `MODEL_DISCUSSION.md` as final results.
- **Never invent references.** Verify each citation before it goes into the paper.
- **Rubric weights decide where effort goes:**
  - results reporting: 4 points;
  - do-file quality: 4 points;
  - each of the other six items (writing, RQ, methods/data, cleaning, descriptive statistics, conclusion): 2 points.

## Data rules (CB 2024 Georgia; verified)
- **Variable names are upper case**, and Stata is case-sensitive.
  - Age is `RESPAGE`. `AGE`, `AGEGROUP` and `HAVEJOB` do **not** exist.
  - Build employment from `EMPLSIT_1`: codes 5 and 6 = employed.
- **Special codes: recode selectively, variable by variable. Never `mvdecode _all`.**
  - −1 DK, −2 refused, −3 interviewer error, −9 break-off → usually missing.
  - −7 legal skip → treat according to the question.
  - **−5 is an item-specific substantive answer** (e.g. "Never had a job"). It is not ordinary missing.
  - **`ETHNIC` 999 = "Other ethnicity"**, a real category.
- **Recode before using factor notation:** `i.` rejects negative values.
- **Guard constructed dummies against Stata's missing-value ordering**, where missing sorts above every number: `gen x = (v >= k) if !missing(v)`.
- **Survey design:** use CRRC's recommended setting and estimate with `svy, subpop(insample):`. Do not drop incomplete cases.
  ```stata
  svyset PSU [pweight=INDWT], strata(SUBSTRATUM) fpc(NPSUSS) singleunit(certainty) ///
         || ID, fpc(NHHPSU) || _n, fpc(NADHH)
  ```
- **Inference after `svy` uses Wald tests** (`test`/`testparm`). `lrtest`, `linktest`, `estat classification` and `lroc` do not run after `svy`. If they are used, run them on a separate unweighted logit and label them as unweighted diagnostics.
- **Report average marginal effects / discrete changes** (`margins, dydx(*)`), not only coefficients. Compare models on the same sample and on the probability scale.
- **Report weighted shares.** The unweighted sample is 66% female, with a mean age of 54.

## Do-file conventions
- **Header:** title, author, date, data source and URL.
- **Setup:** `version`, `clear all`, one `global root`, and a log file.
- **Sections follow the paper:**
  1. setup and packages;
  2. load;
  3. cleaning and construction, with `tab ..., missing` checks and `assert` statements;
  4. sample flow;
  5. `svyset`;
  6. descriptives;
  7. models;
  8. margins and tests;
  9. robustness;
  10. exports.
- **Comments explain *why*.** Keep code simple and standard.
- **Packages:** the only extra package is `estout` (`capture ssc install estout`). Avoid other package dependencies.

## Environment notes
- **Stata is NOT installed on this machine.** Stata code cannot be run here, so write it carefully and tell the user it is untested.
- **Python 3.12** (pandas, statsmodels) is available as `py -E -P` for checking data only.
- **Downloaded documentation** is in `docs/`: questionnaire, methodological note, factsheet.
- **GPT-6 Astra** can be reached through the Codex CLI bundled with the VS Code extension (`~/.vscode/extensions/openai.chatgpt-*/bin/windows-x86_64/codex.exe exec`) using the user's ChatGPT sign-in. Never use paid API billing.

## Working style
- Before adding scope, check the time left against the deadline: core model, then tables, then writing, then a clean rerun, then submission.
- Do not delete or overwrite project files without looking at them first and telling the user.

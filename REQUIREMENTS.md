# Course Project Requirements: Advanced Econometrics (ISET MA in Economics)

> Source documents: `Ad Econometrics Syllabus 2026 MT2.pdf` and `Course Project guidelines.pdf`.
> Use this file as the single reference for choosing a research question, picking methods, and planning the remaining work.

---

## 1. Hard facts and deadlines

| Item | Requirement |
|---|---|
| Course | Advanced Econometrics, ISET MA in Economics (Prof. Karine Torosyan), miniterm 2 of 2026 |
| Weight in course grade | **20 of 100 points** |
| Team | Solo **or** a pair |
| Deadline | **11:59 pm, Friday, Dec 11** (that is **today**, 2026-12-11) |
| Late penalty | **−20% of the grade for each day late** |
| Software | **Stata** (a do-file is required) |
| Data | Free choice. The suggested source is the latest **CRRC Caucasus Barometer (CB)** survey. **CB 2024 Georgia is already downloaded** to `data/raw/`; see Section 6. |

### Deliverables (all three are required)
1. **Word file (.docx)** with the empirical paper.
2. **A working do-file (.do)** that performs **ALL** steps of the analysis, from loading the raw data to producing the final tables and figures.
3. **The original dataset(s)**, or links to them.

### Paper format constraints
- **At most 10 pages**, counting references, tables and figures.
- **11 pt font, single spacing.**
- Proper referencing, with a consistent citation style and a reference list.
- English suitable for an academic empirical paper.
- Content: the question, the data, the analysis performed, the results and the conclusions.

---

## 2. Course content: which methods are allowed

The guidelines say the research question must be analysable "using some of the methods we cover in the course." The course covers **cross-sectional** maximum likelihood and qualitative or limited dependent variable models. Panel and time-series methods are **outside** the course. OLS or LPM can appear only as a baseline or comparison, never as the main method.

### 2.1 Topics covered (syllabus)

| Block | Topics | Readings |
|---|---|---|
| Maximum likelihood estimation | MLE and its properties; estimating the asymptotic covariance matrix; hypothesis testing in MLE (Wald, LR, LM) | Greene Ch. 17; Wooldridge Ch. 13 |
| Discrete choice | Binary response (logit, probit); unordered multiple response (multinomial logit, conditional logit, mixed logit); ordered response (ordered probit/logit); count data (Poisson) | Greene Ch. 21; Wooldridge Ch. 15, 19 |
| Limited dependent variables | Truncated regression; censored regression (Tobit); sample selection (Heckman) | Greene Ch. 22; Wooldridge Ch. 16, 17, 20 |

Other course texts: Cameron & Trivedi, *Microeconometrics: Methods and Applications* (2005); Long & Freese, *Regression Models for Categorical Dependent Variables Using Stata*, 2nd ed.

### 2.2 Lab sessions (the Stata toolkit students are expected to use)

| Lab | Content | Typical Stata commands |
|---|---|---|
| Lab 1 | Binary choice | `logit`, `probit`, `margins, dydx(*)`, `estat classification`, `lroc`, `linktest`, `test`, `lrtest` |
| Lab 2 | Multiple choice | `mlogit`, `clogit`/`asclogit` (`cmclogit`), `mixlogit`/`cmmixlogit`, IIA tests (`hausman`, `suest`) |
| Lab 3 | Ordered and count | `oprobit`, `ologit`, Brant test (`brant`, SPost), `poisson`, `nbreg` (overdispersion check), `estat gof` |
| Lab 4 | Truncation, censoring, selection | `truncreg`, `tobit`, `heckman` (two-step and MLE), `heckprobit` |

Helpful packages: `estout`/`esttab` (for publication tables) and SPost13 (`mtable`, `mchange`, `brant`, `fitstat`) from Long & Freese.

### 2.3 Choosing a model from the dependent variable

| Type of dependent variable (DV) | Main model(s) | Diagnostics and tests expected |
|---|---|---|
| Binary (yes/no) | Logit / probit (LPM as a comparison) | Average marginal effects (AMEs), pseudo-R², classification table, ROC, LR/Wald tests, linktest |
| Unordered categories (≥3) | Multinomial logit; conditional or mixed logit if there are alternative-specific regressors | Relative risk ratios (RRR) or marginal effects for each outcome, IIA test, test for combining categories |
| Ordered categories (Likert scale, 1–4 or 1–5) | Ordered probit / ordered logit | Marginal effects on each outcome probability, cut-points, Brant / parallel-lines test, comparison with binary collapse |
| Count (0, 1, 2, …) | Poisson; negative binomial if overdispersed | Overdispersion test (LR test of α), incidence rate ratios (IRR), predicted vs. observed counts, excess zeros |
| Censored continuous (piled up at a bound, e.g. 0 spending) | Tobit | Compare with OLS, decompose marginal effects (unconditional, conditional, probability) |
| Truncated sample | Truncated regression | Comparison with OLS on the truncated sample |
| Outcome observed only for a selected group (e.g. wages of workers) | Heckman selection (MLE or two-step), Heckprobit | Exclusion restriction justified, test of ρ / inverse Mills ratio (λ) |

**Strategy for a high mark:** one main model that fits the DV, plus at least one robustness or comparison model (logit vs. probit, ordered vs. binary collapse, Poisson vs. negative binomial, OLS vs. Tobit, OLS vs. Heckman). Report **marginal effects**, not only raw coefficients. Show at least one formal MLE-based **hypothesis test** (LR or Wald), since testing is a core course topic.

---

## 3. Grading rubric and what each item means in practice

| # | Rubric item | Points | Concrete to-do |
|---|---|---|---|
| 1 | Paper is properly written: length limit met, proper formatting including referencing, appropriate English | 2 | ≤10 pages, 11 pt, single spacing; a consistent citation style; numbered sections; proofread |
| 2 | Research question clearly stated and motivated | 2 | One explicit RQ sentence in the introduction; why it matters (policy or economic relevance, Georgian/Caucasus context); a short link to the literature |
| 3 | Relevant methods/model and data (variables) identified and motivated | 2 | Explain **why** this model fits the type of DV; define the DV and every regressor (survey question code and wording); state expected signs |
| 4 | Data properly processed, cleaned and checked | 2 | Recode special or missing codes; construct and recode variables; check sample size after each restriction; document everything in the do-file and briefly in the paper |
| 5 | Data properly summarized: summary stats for the DV and **all** IVs presented and discussed, strange or special values noted and checked | 2 | Table 1 with descriptive statistics for every variable (N, mean, SD, min, max, or shares for categories); a distribution of the DV (tabulation or histogram); a comment on any odd values |
| 6 | Model estimated; results properly reported (tables and figures consistently formatted, numbered, titled, main findings highlighted) and analysed | **4** | Regression tables made with `esttab`; marginal-effects table; a margins plot if helpful; interpretation of size, sign and significance; diagnostics and tests |
| 7 | Conclusion: brief summary, how the findings answer the RQ, major limitations acknowledged and discussed | 2 | Answer the RQ directly; limitations such as causality vs. correlation, omitted variables, self-reported survey data, nonresponse, external validity, functional-form assumptions |
| 8 | Do-file complete and functional, structure follows the paper, logical and optimal code, well commented | **4** | Runs from start to finish on a clean Stata session; sections mirror the paper; relative paths or one global for the path; a log file; comments throughout |
| | **Total** | **20** | |

The two highest-weighted items are **results reporting (4)** and the **do-file (4)**.

---

## 4. Required paper structure (suggested page budget for 10 pages)

1. **Title, author(s), abstract** (optional, a few lines): about 0.25 page
2. **Introduction**: research question, motivation, contribution, short literature review. About 1–1.5 pages
3. **Data**: source (CB wave, year, country or countries, sample size, sampling design), variable definitions, cleaning steps, **Table 1 (descriptive statistics)**. About 2 pages
4. **Methodology**: model specification and equation, why the model suits the DV, the MLE framework, identification assumptions, which tests are used. About 1.5 pages
5. **Results**: main estimates, marginal effects, robustness or alternative specifications, diagnostic tests, interpretation. About 3 pages including tables and figures
6. **Conclusion**: summary, answer to the RQ, limitations, possible extensions. About 0.75 page
7. **References**: about 0.5 page
8. *(Optional) Appendix* still counts toward the 10-page limit, so keep it minimal.

Formatting: number and title all tables and figures consistently ("Table 1: …", "Figure 1: …"), give each a notes line (standard errors, significance stars, weights, N), and refer to each one in the text.

---

## 5. Required do-file structure

The do-file must mirror the paper sections:

```stata
*==============================================================*
* Project: <title>
* Author(s): <names>      Date: <date>
* Data: CRRC Caucasus Barometer <year> (<file name>), source URL
* Purpose: replicates every table and figure in the paper
*==============================================================*
version 17
clear all
set more off
capture log close
global root "<project folder>"          // the only line to change
log using "$root/output/project_log.log", replace text

*--- 0. Packages (install if missing) -------------------------*
* ssc install estout ; net install spost13_ado ...

*--- 1. Load data ---------------------------------------------*
*--- 2. Data cleaning and variable construction (Data section)*
*--- 3. Descriptive statistics (Table 1, DV distribution) ----*
*--- 4. Model estimation (Methodology/Results) ---------------*
*--- 5. Marginal effects and post-estimation tests -----------*
*--- 6. Robustness / alternative specifications --------------*
*--- 7. Export tables and figures ----------------------------*
log close
```

Checklist:
- Runs **from start to finish without errors** on a fresh Stata session.
- Uses no manual steps or point-and-click actions; every number in the paper comes from the code.
- Does not overwrite the raw data: save cleaned data under a new file name.
- Comments explain *why*, not only *what*.

---

## 6. Data: CRRC Caucasus Barometer 2024, Georgia (downloaded and checked)

**About the survey.** The Caucasus Barometer is a nationally representative household survey of adults, run by CRRC. It covers:
- socio-economic conditions, employment and household finances;
- trust in institutions and political attitudes;
- migration;
- values, media use and more.

**2024 is the latest wave.** The 2021 and 2024 waves covered only Georgia and Armenia; this project uses the **Georgia** file. The facts below were checked against the downloaded files on 2026-12-11. CB data was read with Python/pandas, because Stata is not installed on this machine; the do-file should repeat the checks with `describe`, `codebook`, `label list` and `tab ..., missing`.

### 6.1 Files in the project folder

| File | Path | Source |
|---|---|---|
| Dataset (Stata `.dta`, release 118) | `data/raw/CB_2024_Georgia_dataset.dta` (**never overwrite**) | https://caucasusbarometer.org/downloads/attachments/3f922be98eb45abb260673bc7f349a7f (listed at https://caucasusbarometer.org/en/surveys/cb/) |
| Questionnaire (English, regional) | `docs/CB_2024_Regional_questionnaire_ENG.pdf` | same page |
| Methodological note | `docs/CB_2024_Georgia_Methodological_Note.pdf` | same page |
| Factsheet | `docs/CB_2024_Georgia_Factsheet_ENG.pdf` | same page |

The online codebook and data-analysis tool are at https://caucasusbarometer.org/en/cb2024ge/codebook/.

**Do not rely on the online tool for coding.** It renames and collapses some variables: it shows `AGE`/`AGEGROUP` and `HAVEJOB`, and collapses `LIFESAT` to 5 points. The `.dta` file is the authority.

### 6.2 Sample and design

- **N = 1,509** complete interviews and **268 variables**. All respondents are adults aged 18 or older.
- Fieldwork ran from 16 April to 13 May 2024, by face-to-face interview. The response rate is 23% (AAPOR RR1). Abkhazia and South Ossetia are not covered.
- The sample is a multi-stage stratified cluster sample:
  - **9 substrata** (`SUBSTRATUM`): Capital, plus urban and rural strata for NE, NW, SE and SW.
  - **158 PSUs** (`PSU`, electoral precincts). Each PSU belongs to one stratum, and every stratum has at least two PSUs.
- **Weights:**
  - `INDWT`: individual-level questions.
  - `HHWT`: household-level questions.
  - Weights correct for selection probability and nonresponse, and are calibrated to the 2014 census by age, sex and geography.
- **The unweighted sample is skewed**, so weights are essential for descriptive shares:
  - It is 66% female (992 of 1,509).
  - The mean age is 54.
- **Variance estimation:** the methodological note recommends this survey setting for individual-level analysis (variable names in upper case, as in the file):
  ```stata
  svyset PSU [pweight=INDWT], strata(SUBSTRATUM) fpc(NPSUSS) singleunit(certainty) ///
         || ID, fpc(NHHPSU) || _n, fpc(NADHH)
  ```
  Here `NPSUSS` is the number of PSUs per substratum, `NHHPSU` the number of households per PSU, and `NADHH` the number of adults per household.
  - A simpler first-stage setting, `svyset PSU [pw=INDWT], strata(SUBSTRATUM)`, is a fallback, but CRRC does not document it. If you use it, say so in the paper.
  - Commands such as `lrtest`, `estat classification`, `lroc` and `linktest` do **not** run after `svy`.

### 6.3 Special codes: recode selectively, variable by variable

| Code | Meaning in CB 2024 GE | Treatment |
|---|---|---|
| −1 | Don't know | Usually missing. Report the share, because it can be informative. |
| −2 | Refuse to answer | Missing |
| −3 | Interviewer error | Missing |
| −4 | "I do not trust TV stations" (one variable only) | Specific to that item |
| **−5** | **Item-specific substantive "not applicable" answer**, e.g. "Never had a job", "No such member", "None", "I do not use any", "I do not watch TV" | **Not ordinary missing.** Decide for each variable; it is often a real 0 or its own category. |
| −7 | Legal skip (the question was not asked of this respondent) | Missing, or a structural zero, depending on the question |
| −9 | Break off | Missing |
| **999** | `ETHNIC`: "Other ethnicity" | A real category, **not** missing |

**Never run `mvdecode _all`.** Run `label list` first. After recoding, guard every constructed dummy against Stata's missing-value ordering: missing sorts above every number, so write `gen x = (v >= 3) if !missing(v)`.

### 6.4 Selected verified variables

Counts are **unweighted** unless stated otherwise. DK = don't know; RA = refused.

| Variable | Content and coding | Notes |
|---|---|---|
| `RESPAGE` | Age in years, continuous, 18–92 (mean 54.0, SD 18.0), no missing values | The age variable in the file. **`AGE`/`AGEGROUP` do not exist**, so create age groups yourself. |
| `RESPSEX` | 1 = Male (517), 2 = Female (992) | |
| `RESPEDU` | 8 levels: 1 none (6), 2 primary (41), 3 incomplete secondary (79), 4 completed secondary (520), 5 secondary technical (311), 6 incomplete higher (40), 7 completed higher (502), 8 postgraduate (10) | Group the levels, e.g. ≤ secondary / vocational / some higher or more. |
| `SETTYPE` | 1 Capital (429), 2 Urban (436), 3 Rural (644) | Its variable label is "Stratum". |
| `ETHNIC` | Georgian 1,311; Azerbaijani 134; Armenian 47; other groups 17 (including 999) | A minority dummy has 198 cases. |
| `INTLANG` | Interview language: Georgian 1,355; Azerbaijani 131; Armenian 23 | |
| `HHSIZE`, `HHASIZE`, `NADHH` | Household size 1–10; adult members | No missing values in `HHSIZE`. |
| `EMPLSIT_1` | Primary activity: 1 retired (473), 2 student (27), 3 not employed and not looking (198), 4 not employed and looking (129), 5 working (452), 6 self-employed (199), 7 disabled (14); 17 coded −1/−2/−3 | **`HAVEJOB` does not exist.** Build `employed` from codes 5 and 6. |
| `ECONSTN` | Household economic situation, 5 levels: 1 not enough for food (191), 2 food only (442), 3 food and clothes (625), 4 some durables (154), 5 anything (53) | 44 missing (DK or refusal). Level 5 is small. |
| `PERSINC_1`, `MONYTOT_1` | Personal income and household income | Bracketed or household-level, so not suitable as a continuous wage. |
| `INCSOU*` | Sources of household income (yes/no each), e.g. `INCSOUAB` = money from relatives abroad (317 yes) | |
| `SAVINGS`, `DEBTSHH`, `BANKACC`, `OWN*` | Savings, debts, bank account (74% yes), durable assets | |
| `MIGSHRT` | "If you had a chance, would you leave Georgia **for a certain period of time** to live somewhere else?" 1 = Yes (572), 0 = No (908), DK 27, RA 2 | **Weighted yes = 45.7%**, unweighted 38.6%. Asked of everyone, so not routed. |
| `EMIGRAT` | Same question with "**forever**": Yes 114, No 1,373, DK/RA 22 | Weighted yes = 8.9%. |
| `FAMCLAB` | "Do you have a family member or close relative currently living abroad?" Yes 862, No 643, DK/RA 4 | Weighted yes = 58.4%. |
| `KNOWENG`, `KNOWRUS`, `COMPABL` | Language and computer skills, 4 levels | `KNOWENG` has 60 DK. |
| `LIFESAT` | Life satisfaction, **10-point scale** (1–10) in the raw file | 5 missing. |
| `HLTHRAT`, `RATEHAP` | Self-rated health; happiness | |
| `FRQINTR` | Internet use: every day 1,061; weekly 88; monthly 18; less often 44; never 289 | |
| `POLDIRN`, `TRU*`, `EUSUPP`, `NATOSUPP` | Political direction (12.7% DK or refusal), trust in institutions, EU and NATO support | |

All variable names are upper case in the file; Stata is case-sensitive.

### 6.5 Model fit by variable type

Most CB questions are yes/no, unordered categorical or ordinal Likert items, so logit/probit, ordered and multinomial models are the natural fit. Two other model families have limited scope here:
- **Counts:** count-like variables exist, e.g. the number of `OWN*` assets or household size, so Poisson or negative binomial models are possible.
- **Tobit and Heckman:** these have **limited scope**, because income is bracketed and there is no continuous wage or spending variable.

---

## 7. Criteria for a good research question

The research question should:
1. Have a dependent variable whose type maps cleanly to one of the course models (Section 2.3).
2. Be answerable with variables actually available in the chosen CB wave, with enough non-missing observations (aim for N in the high hundreds or more).
3. Be motivated by economic or policy relevance to Georgia or the South Caucasus, with at least a few published references to cite.
4. Allow a comparison or robustness check within the course toolkit.
5. Be feasible to finish, write up and debug within the remaining time.
6. Be framed honestly as an association, unless a credible identification argument exists. This should be discussed under limitations.

---

## 8. Planning checklist (remaining steps)

- [x] Download the latest CB Stata file and questionnaire; save the original copy untouched. Done: CB 2024 Georgia is in `data/raw/` and the documentation is in `docs/`.
- [ ] Shortlist 2–3 candidate RQs, check variable availability and missingness, and pick one.
- [ ] Define the DV and the regressors; write down expected signs.
- [ ] Clean the data: recode special codes selectively (Section 6.3), recodes, dummies, sample restrictions (track N).
- [ ] Produce descriptive statistics for **all** variables and the DV distribution.
- [ ] Estimate the main model with robust or survey-adjusted standard errors.
- [ ] Compute marginal effects and run hypothesis tests (LR/Wald) and model-specific diagnostics.
- [ ] Estimate at least one alternative or robustness specification.
- [ ] Export formatted tables (`esttab`) and figures (`marginsplot`, `graph export`).
- [ ] Write the paper (≤10 pages, 11 pt, single spacing) in Word, with references.
- [ ] Re-run the full do-file from a clean session and confirm every number in the paper matches.
- [ ] Submit the Word file, do-file and dataset or link **before 11:59 pm, Dec 11**.

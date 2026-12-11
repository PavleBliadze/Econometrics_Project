// build_paper.js: builds the Word paper from output/results.json and output/fig1.png
// so that no number in the text is typed by hand.
// Run from the project root: node code/build_paper.js  (requires the npm package "docx")
const fs = require("fs");
const path = require("path");
const docx = require(process.env.DOCX_MODULE || "docx");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, AlignmentType, Table, TableRow, TableCell,
  WidthType, BorderStyle, ImageRun, FootnoteReferenceRun,
} = docx;

const ROOT = path.resolve(__dirname, "..");
const R = JSON.parse(fs.readFileSync(path.join(ROOT, "output", "results.json"), "utf8"));
const OUTFILE = path.join(ROOT, "paper", "Bliadze_Chaduneli_CB2024_migration.docx");

// ---------- number helpers ----------
const pp = (x) => (100 * x).toFixed(1);                 // proportion -> percentage points / percent
const f1 = (x) => x.toFixed(1), f2 = (x) => x.toFixed(2), f3 = (x) => x.toFixed(3);
const pv = (p) => (p < 0.001 ? "< 0.001" : "= " + p.toFixed(3));
const star = (p) => (p < 0.01 ? "***" : p < 0.05 ? "**" : p < 0.1 ? "*" : "");
const N0 = (n) => n.toLocaleString("en-US");
const A = R.main_ame, T = R.tests, D = R.diagnostics_unweighted, H = R.heterogeneity;
const flow = R.sample_flow.map((r) => r[1]);
const Nmain = flow[flow.length - 1];
const desc = Object.fromEntries(R.descriptives.map((r) => [r.var, r]));
const grp = Object.fromEntries(R.willingness_by_group.map((r) => [r.group, r]));
const rob = R.robustness;
const od = R.outcome_distribution;
const validYesW = od["Yes"].wshare / (od["Yes"].wshare + od["No"].wshare);
const dkN = od["Don't know"].n + od["Refuse to answer"].n;
const Fstr = (t) => `F(${t.df1}, ${t.df2}) = ${f2(t.F)}, p ${pv(t.p)}`;

// ---------- paragraph helpers ----------
const FONT = "Times New Roman";
function runs(text) {
  // supports *italic* segments
  return text.split(/(\*[^*]+\*)/).filter(Boolean).map((s) =>
    s.startsWith("*") ? new TextRun({ text: s.slice(1, -1), italics: true, font: FONT, size: 22 })
                      : new TextRun({ text: s, font: FONT, size: 22 }));
}
const P = (text, opts = {}) => new Paragraph({ children: runs(text), alignment: AlignmentType.JUSTIFIED,
  spacing: { after: 100, line: 240 }, ...opts });
const H1 = (text) => new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun({ text, bold: true, font: FONT, size: 24 })],
  spacing: { before: 200, after: 80 }, keepNext: true });
const caption = (text) => new Paragraph({ children: [new TextRun({ text, bold: true, font: FONT, size: 20 })],
  spacing: { before: 120, after: 60 }, keepNext: true });
const note = (text) => new Paragraph({ children: [new TextRun({ text, font: FONT, size: 16, italics: false })],
  spacing: { before: 40, after: 120 }, alignment: AlignmentType.JUSTIFIED });

// ---------- table helper ----------
const TW = 9026; // A4 text width with 1-inch margins, in DXA
const thin = { style: BorderStyle.SINGLE, size: 4, color: "000000" };
const none = { style: BorderStyle.NONE, size: 0, color: "FFFFFF" };
function table(widths, rows, headerRows = 1) {
  const sum = widths.reduce((a, b) => a + b, 0);
  const cw = widths.map((w) => Math.round((w / sum) * TW));
  cw[cw.length - 1] += TW - cw.reduce((a, b) => a + b, 0);
  const n = rows.length;
  return new Table({
    width: { size: TW, type: WidthType.DXA }, columnWidths: cw,
    rows: rows.map((r, i) => new TableRow({
      cantSplit: true,
      children: r.map((c, j) => {
        const isPanel = typeof c === "object" && c.panel;
        const text = isPanel ? c.panel : String(c);
        return new TableCell({
          width: { size: isPanel ? TW : cw[j], type: WidthType.DXA },
          columnSpan: isPanel ? r.length === 1 ? widths.length : 1 : 1,
          borders: { top: i === 0 ? thin : none, bottom: i === headerRows - 1 || i === n - 1 ? thin : none, left: none, right: none },
          margins: { top: 10, bottom: 10, left: 60, right: 60 },
          children: [new Paragraph({ alignment: j === 0 ? AlignmentType.LEFT : AlignmentType.CENTER,
            children: [new TextRun({ text, font: FONT, size: 17, bold: i < headerRows || isPanel, italics: isPanel })] })],
        });
      }),
    })),
  });
}

// ---------- Table 1 ----------
const t1rows = [["Variable", "Weighted mean / share", "SE", "Unweighted mean", "Min", "Max"]];
for (const r of R.descriptives) {
  const dec = r.var.startsWith("Age") || r.var.startsWith("Household size") ? 2 : 3;
  t1rows.push([r.var, r.wmean.toFixed(dec), r.se.toFixed(3), r.umean.toFixed(dec), String(r.min), String(r.max)]);
}
t1rows.push([{ panel: "Panel B. Weighted share willing to leave temporarily, by group" }]);
for (const r of R.willingness_by_group) t1rows.push([r.group, f3(r.share), f3(r.se), "", "", `N = ${N0(r.n)}`]);

// ---------- Table 2 ----------
const lab = {
  fam: "Relative abroad", age10: "Age (per 10 years)", "age10^2": "Age squared", female: "Female",
  "edu=2": "Education: secondary technical", "edu=3": "Education: some higher or more",
  "settype=2": "Settlement: other urban", "settype=3": "Settlement: rural", minority: "Ethnic minority",
  employed: "Employed", "econ=2": "Econ. situation: food only", "econ=3": "Econ. situation: food and clothes",
  "econ=4": "Econ. situation: durables or better", hhsize: "Household size", _cons: "Constant",
};
const t2rows = [["Variable", "Coefficient", "SE", "AME", "SE", "95% CI of AME"]];
const order = Object.keys(R.main_coef).filter((k) => k !== "_cons").concat(["_cons"]);
for (const k of order) {
  const c = R.main_coef[k], a = A[k];
  t2rows.push([lab[k], f3(c.b) + star(c.p), f3(c.se),
    a ? f3(a.est) + star(a.p) : "", a ? f3(a.se) : "", a ? `[${f3(a.lo)}, ${f3(a.hi)}]` : ""]);
}

// ---------- Table 3 ----------
const t3rows = [["Specification", "AME of relative abroad", "SE", "95% CI", "N"]];
for (const r of rob) t3rows.push([r.spec, f3(r.est) + star(r.p), f3(r.se), `[${f3(r.lo)}, ${f3(r.hi)}]`, N0(r.N)]);

// ---------- text ----------
const famNo = grp["Relative abroad: no"], famYes = grp["Relative abroad: yes"];
const body = [];
body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 80 },
  children: [new TextRun({ text: "Family Ties Abroad and Willingness to Migrate Temporarily: Evidence from Georgia", bold: true, font: FONT, size: 30 })] }));
body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 40 },
  children: [new TextRun({ text: "Pavle Bliadze and Nika Chaduneli", font: FONT, size: 22 })] }));
body.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
  children: [new TextRun({ text: "Advanced Econometrics, ISET MA in Economics. Course project, December 2026", font: FONT, size: 20, italics: true })] }));
body.push(P(`*Abstract.* We study whether adults in Georgia who have a family member or close relative living abroad are more willing to leave the country temporarily. Using the 2024 Caucasus Barometer (N = ${N0(Nmain)} after cleaning), we estimate survey-weighted logit models that account for the stratified cluster design and report average marginal effects. Having a relative abroad is associated with a ${pp(A.fam.est)} percentage-point higher probability of being willing to leave temporarily (95% CI ${pp(A.fam.lo)} to ${pp(A.fam.hi)}), holding age, sex, education, settlement type, ethnicity, employment, household economic situation and household size constant. The estimate is almost unchanged across probit, linear probability, unweighted and reduced specifications, and falls modestly when household remittance receipt is added. Willingness declines steeply with age. The association appears larger among ethnic minorities, but this result rests on small cells and is exploratory.`, { spacing: { after: 160 } }));

body.push(H1("1. Introduction"));
body.push(P(`Emigration is a defining feature of post-Soviet Georgia. A large share of households have relatives abroad, and remittances are an important source of household income (Gerber and Torosyan, 2013). Who wants to leave, and why, therefore matters for labour supply, human capital and policy. This paper asks: *How is having relatives abroad associated with willingness to migrate temporarily from Georgia?*`));
body.push(P(`Migration theory gives two competing predictions. Network theory argues that relatives and friends abroad lower the costs and risks of moving by providing information, housing and job contacts, so networks should raise migration aspirations (Massey et al., 1993). Cross-country evidence from the Gallup World Poll supports this: diaspora networks are among the strongest predictors of the share of people who wish to emigrate (Docquier, Peri and Ruyssen, 2014; Manchin and Orazbayev, 2018). The New Economics of Labour Migration, in contrast, treats migration as a household strategy to diversify income risk (Stark and Bloom, 1985). A household that already has a member abroad may need fewer additional migrants, which would weaken or reverse the association. The sign is therefore an empirical question.`));
body.push(P(`We study *willingness*, not actual migration. Aspirations and the ability to realise them are distinct (Carling and Schewel, 2018; de Haas, 2021), but stated intentions are strongly associated with recorded migration flows (Tjaden, Auer and Laczko, 2019), so they are informative about migration pressure. We expect (H1) a positive association between relatives abroad and willingness to leave, (H2) a negative association with age, and (H3) that the association with relatives abroad partly overlaps with household economic channels such as remittances. All results are associations in a single cross-section; we do not claim causal effects.`));

body.push(H1("2. Data"));
body.push(P(`We use the Georgian sample of the 2024 Caucasus Barometer (CB), a nationally representative household survey of adults conducted by the Caucasus Research Resource Centers (CRRC, 2024). Fieldwork took place between 16 April and 13 May 2024; ${N0(flow[0])} face-to-face interviews were completed (AAPOR RR1 response rate 23%). The sample is a multi-stage stratified cluster sample with ${R.design.n_strata} substrata and ${R.design.n_psu} primary sampling units (PSUs). The data provide individual weights that correct for selection probabilities and nonresponse and are calibrated to census age, sex and settlement totals.`));
body.push(P(`The dependent variable is the answer to "If you had a chance, would you leave Georgia for a certain period of time to live somewhere else?" (MIGSHRT; 1 = yes, 0 = no). The key regressor is whether the respondent has "a family member or close relative currently living abroad" (FAMCLAB). Controls are age (RESPAGE, in decades centred at 45, with a square term), sex, education (secondary or less; secondary technical; some higher or more, which includes incomplete higher education), settlement type (capital, other urban, rural), ethnic minority (not ethnic Georgian), employment (working or self-employed, from EMPLSIT_1), the household's self-assessed economic situation (four groups, with the two best-off categories pooled) and household size.`));
body.push(P(`CB uses negative codes for non-substantive answers: -1 don't know, -2 refusal, -3 interviewer error, -7 legal skip and -9 break-off. Code -5 marks item-specific substantive answers (for example "never had a job"), and ethnicity uses 999 for "other ethnicity". We therefore recoded special values variable by variable rather than with a blanket rule. Don't-know answers and refusals on the outcome (${N0(dkN)} cases, ${pp(dkN / flow[0])}%) are treated as missing, and code 999 is kept as a minority category. Starting from ${N0(flow[0])} respondents, ${N0(flow[1])} give a valid answer on the outcome, ${N0(flow[2])} also on FAMCLAB, ${N0(flow[3])} also on employment, and ${N0(Nmain)} also on the economic situation. This last group is the analysis sample. All other variables are complete. Incomplete cases are flagged rather than dropped, so that variance estimation keeps the full design.`));
body.push(P(`Table 1 summarises every variable. Two features stand out. First, weighting matters: the unweighted sample is ${pp(desc["Female"].umean)}% female with a mean age of ${f1(desc["Age in years (RESPAGE)"].umean)}, while the weighted figures are ${pp(desc["Female"].wmean)}% and ${f1(desc["Age in years (RESPAGE)"].wmean)}. The unweighted share willing to leave (${pp(desc["Willing to leave temporarily (MIGSHRT)"].umean)}%) therefore understates the weighted share (${pp(desc["Willing to leave temporarily (MIGSHRT)"].wmean)}%; ${pp(validYesW)}% among all valid answers), so we report weighted statistics throughout. Second, willingness is high and unequally distributed: ${pp(famYes.share)}% of those with a relative abroad are willing to leave, against ${pp(famNo.share)}% of those without, and willingness falls from ${pp(grp["Age 18-34"].share)}% among 18-34-year-olds to ${pp(grp["Age 55+"].share)}% among those aged 55 and over. Ethnic minorities make up ${pp(desc["Ethnic minority"].wmean)}% of the weighted sample (${N0(grp["Ethnic minority"].n)} respondents), most of them rural.`));

body.push(caption("Table 1. Descriptive statistics, analysis sample"));
body.push(table([3.6, 1.3, 0.8, 1.2, 0.6, 0.8], t1rows));
body.push(note(`Notes: N = ${N0(Nmain)}. Panel A: weighted means or shares use the individual weight (INDWT); SE = linearized standard error under the CRRC design (strata, PSUs, finite population correction). Panel B: weighted share answering "yes" to MIGSHRT within each group. Source: CRRC Caucasus Barometer 2024, Georgia; authors' calculations.`));

body.push(H1("3. Methodology"));
body.push(P(`Let y∗ᵢ = x′ᵢβ + εᵢ be a latent propensity to leave, with yᵢ = 1 if y∗ᵢ > 0. If εᵢ follows a standard logistic distribution, Pr(yᵢ = 1 | xᵢ) = Λ(x′ᵢβ), the logit model. The parameters are estimated by maximum likelihood. Because the data come from a complex survey, we maximise the weighted (pseudo-)log-likelihood Σᵢ wᵢ[yᵢ ln Λ(x′ᵢβ) + (1 − yᵢ) ln(1 − Λ(x′ᵢβ))], with wᵢ the sampling weight. Standard errors come from Taylor linearization (a sandwich estimator that uses between-PSU variation within strata), following CRRC's recommended multistage survey setting. With weights, the usual information-matrix variance is invalid, and the design reduces the effective sample size. Estimation uses the subpopulation of complete cases while keeping all PSUs in the design (${R.design.df} design degrees of freedom).`));
body.push(P(`Logit coefficients are hard to compare across models, because they are scaled by the unobserved error variance (Mood, 2010). We therefore report average marginal effects (AMEs). For a binary or categorical regressor, the AME is the weighted average difference in predicted probabilities when the variable is switched between categories and all other covariates keep their observed values. For age it is the average derivative, which includes the squared term. We test hypotheses with design-adjusted Wald tests (F statistics), because likelihood-ratio (LR) tests are not valid for pseudo-likelihoods. LR tests, the link test, the classification table and the ROC curve are reported only as fit diagnostics from an unweighted logit on the same sample.`));
body.push(P(`Employment and the household's economic situation may themselves be outcomes of a relative's migration, for example through remittances. Controlling for them can therefore absorb part of the association with FAMCLAB. We report the main model with these controls, a reduced model without employment and the economic situation on the same sample, and a model that adds household remittance receipt. As robustness checks, we estimate a probit (normal errors), a linear probability model, an unweighted logit and a model with English skills. Finally, an interaction between FAMCLAB and minority status explores heterogeneity.`));

body.push(H1("4. Results"));
body.push(P(`Table 2 reports the main survey-weighted logit. Having a relative abroad has a coefficient of ${f3(R.main_coef.fam.b)} (odds ratio ${f2(R.main_coef.fam.OR)}). Its AME is ${f3(A.fam.est)}: holding the other characteristics constant, respondents with a relative abroad are ${pp(A.fam.est)} percentage points more likely to be willing to leave temporarily (95% CI ${pp(A.fam.lo)} to ${pp(A.fam.hi)}; ${Fstr(T.fam)}). This is large relative to the weighted mean of ${pp(desc["Willing to leave temporarily (MIGSHRT)"].wmean)}% and supports H1. The positive sign is in line with the network prediction rather than the risk-diversification prediction, although the data cannot separate these mechanisms from shared family preferences.`));
body.push(P(`Age is the strongest correlate. Willingness falls by ${pp(-A.age10.est)} percentage points per decade on average, which supports H2. The squared term is not significant (${Fstr(T.age_squared)}), so the decline is close to linear on the index scale. Education is jointly significant (${Fstr(T.education)}). Respondents with secondary technical education are ${pp(A["edu=2"].est)} points more likely to be willing to leave than those with secondary education or less, while the difference for some higher education (${pp(A["edu=3"].est)} points) is not significant. This is consistent with portable vocational skills, but we cannot test that mechanism. Rural residents are ${pp(-A["settype=3"].est)} points less willing than residents of the capital. Sex, ethnic minority status, employment and household size are not significant. The employment and economic-situation block is jointly insignificant (${Fstr(T.employment_and_economic_block)}), so economic hardship as measured here does not predict willingness once age and networks are accounted for.`));

body.push(caption("Table 2. Survey-weighted logit of willingness to leave Georgia temporarily"));
body.push(table([3.3, 1.1, 0.8, 1.0, 0.8, 1.6], t2rows));
body.push(note(`Notes: N = ${N0(Nmain)} (subpopulation). Linearized standard errors account for strata, PSUs and the finite population correction (${R.design.n_psu} PSUs, ${R.design.n_strata} strata). AME = average marginal effect: discrete change from the base category for factor variables, average derivative for age (including the squared term). Base categories: no relative abroad; male; secondary education or less; capital; ethnic Georgian; not employed; money not enough for food. *** p < 0.01, ** p < 0.05, * p < 0.1.`));

body.push(P(`Figure 1 (panel A) shows predicted probabilities over age. The gap between respondents with and without relatives abroad is present at every age. It is widest in middle age and narrows among the oldest respondents, whose baseline willingness is low. In the unweighted diagnostic logit, the model classifies ${pp(D.correctly_classified)}% of respondents correctly (against ${pp(D.majority_baseline)}% for always predicting "no"), the area under the ROC curve is ${f2(D.AUC)}, McFadden's pseudo-R² is ${f2(D.pseudo_r2)}, and the link test finds no evidence of misspecification (coefficient on the squared prediction p ${pv(D.linktest_hatsq.p)}).`, {}));
body.push(new Paragraph({ children: [
  new TextRun({ text: `The LR, model-based Wald and design-based Wald statistics for FAMCLAB illustrate why the survey design matters.`, font: FONT, size: 22 }),
  new FootnoteReferenceRun(1),
  new TextRun({ text: ` All three reject the null hypothesis decisively, but the design-based statistic is the smallest.`, font: FONT, size: 22 }),
], alignment: AlignmentType.JUSTIFIED, spacing: { after: 100 } }));

const img = fs.readFileSync(path.join(ROOT, "output", "fig1.png"));
body.push(caption("Figure 1. Adjusted probability of willingness to leave temporarily"));
body.push(new Paragraph({ alignment: AlignmentType.CENTER, keepNext: true,
  children: [new ImageRun({ type: "png", data: img, transformation: { width: 580, height: 232 } })] }));
body.push(note(`Notes: Panel A: average predicted probabilities from the main survey logit (Table 2) at each age, by relative-abroad status, with other covariates at observed values; shaded areas are 95% confidence intervals. Panel B: average predicted probabilities from the survey logit with a relative abroad × minority interaction; bars show 95% confidence intervals.`));

body.push(H1("5. Robustness and heterogeneity"));
const r = Object.fromEntries(rob.map((x) => [x.spec.slice(0, 4).trim(), x]));
body.push(P(`Table 3 reports the AME of having a relative abroad across specifications. Without the employment and economic controls, the estimate is ${pp(r["(2)"].est)} points, compared with ${pp(r["(1)"].est)} points in the main model. The probit (${pp(r["(3)"].est)}), linear probability model (${pp(r["(4)"].est)}) and unweighted logit (${pp(r["(5)"].est)}) give nearly identical estimates, so the result depends neither on the link function nor on the weights. Adding English skills changes nothing (${pp(r["(7b)"].est)} points; English block ${Fstr(R.english_test)}). Adding household receipt of money from relatives or friends abroad lowers the estimate from ${pp(r["(6a)"].est)} to ${pp(r["(6b)"].est)} points on a common sample, while remittance receipt is associated with a ${pp(R.remit_ame.est)}-point higher willingness (p ${pv(R.remit_ame.p)}). This is consistent with H3: part of the association overlaps with financial ties to migrants. Because remittances may themselves result from family migration, this comparison describes overlap, not a mediated causal effect.`));

body.push(caption("Table 3. Average marginal effect of having a relative abroad across specifications"));
body.push(table([4.6, 1.5, 0.8, 1.5, 0.7], t3rows));
body.push(note(`Notes: Each row reports the AME (discrete change from 0 to 1) of FAMCLAB. Rows (1)-(4) and (6)-(7) are survey-weighted with linearized SEs; row (5) is unweighted with PSU-clustered SEs. Rows (6a)/(6b) and (7a)/(7b) re-estimate the main model on the smaller common sample before adding the extra variable, so changes are not driven by sample composition. *** p < 0.01, ** p < 0.05, * p < 0.1.`));

const cell = H.cells["minority=1,fam=0"];
body.push(P(`Allowing the association to differ by ethnicity (Figure 1, panel B), the AME of having a relative abroad is ${pp(H.majority.est)} points among ethnic Georgians and ${pp(H.minority.est)} points among ethnic minorities. The difference is ${pp(H.difference.est)} points (95% CI ${pp(H.difference.lo)} to ${pp(H.difference.hi)}; p ${pv(H.difference.p)}). We treat this as exploratory: only ${cell.yes + cell.no} minority respondents in the sample have no relative abroad (${cell.yes} of them willing to leave), so the minority estimate is imprecise. The test was also not specified in advance.`));

body.push(H1("6. Conclusion"));
body.push(P(`We asked how having relatives abroad is associated with willingness to migrate temporarily from Georgia. In the 2024 Caucasus Barometer, adults with a relative abroad are about ${pp(A.fam.est).split(".")[0]} percentage points more likely to say they would leave temporarily, controlling for demographic, educational, regional and economic characteristics. The estimate is stable across logit, probit and linear probability models, weighted and unweighted estimation, and different control sets. Age is the other dominant correlate, while household economic hardship and employment add little. These patterns support the view that family networks abroad are a strong predictor of migration aspirations in Georgia, consistent with cross-country evidence.`));
body.push(P(`The study has several limitations. First, the estimates are associations. Relatives abroad are not randomly assigned: families may share preferences for mobility, and migration decisions are often made jointly, so unobserved household characteristics may drive both variables. Second, the outcome is a hypothetical willingness, not a plan or an observed move, and "temporary" does not identify circular or labour migration. Third, the data are a single cross-section collected during a period of political protest in spring 2024, which may affect stated intentions. Fourth, the 23% response rate and the exclusion of ${N0(flow[0] - Nmain)} incomplete cases may bias the estimates if nonresponse is related to migration attitudes; weights only partly correct for this. Fifth, FAMCLAB is a crude measure that ignores the number of migrants, their destinations and the intensity of contact. Finally, the heterogeneity by ethnicity rests on small cells, and several specifications were estimated, so not every p-value should be read as confirmatory. Panel data that follow respondents and their relatives over time would be needed to separate network effects from shared family characteristics.`));

body.push(H1("References"));
const refs = [
  "Cameron, A. C. and Trivedi, P. K. (2005). *Microeconometrics: Methods and Applications.* Cambridge: Cambridge University Press.",
  "Carling, J. and Schewel, K. (2018). Revisiting aspiration and ability in international migration. *Journal of Ethnic and Migration Studies*, 44(6), 945-963.",
  "CRRC (2024). Caucasus Barometer 2024 Georgia [dataset and methodological note]. Caucasus Research Resource Centers. https://caucasusbarometer.org/en/surveys/cb/ (accessed 11 December 2026).",
  "de Haas, H. (2021). A theory of migration: the aspirations-capabilities framework. *Comparative Migration Studies*, 9, 8.",
  "Docquier, F., Peri, G. and Ruyssen, I. (2014). The cross-country determinants of potential and actual migration. *International Migration Review*, 48(S1), S37-S99.",
  "Gerber, T. P. and Torosyan, K. (2013). Remittances in the Republic of Georgia: Correlates, economic impact, and social capital formation. *Demography*, 50(4), 1279-1301.",
  "Manchin, M. and Orazbayev, S. (2018). Social networks and the intention to migrate. *World Development*, 109, 360-374.",
  "Massey, D. S., Arango, J., Hugo, G., Kouaouci, A., Pellegrino, A. and Taylor, J. E. (1993). Theories of international migration: A review and appraisal. *Population and Development Review*, 19(3), 431-466.",
  "Mood, C. (2010). Logistic regression: Why we cannot do what we think we can do, and what we can do about it. *European Sociological Review*, 26(1), 67-82.",
  "Stark, O. and Bloom, D. E. (1985). The new economics of labor migration. *American Economic Review*, 75(2), 173-178.",
  "Tjaden, J., Auer, D. and Laczko, F. (2019). Linking migration intentions with flows: Evidence and potential use. *International Migration*, 57(1), 36-57.",
  "Wooldridge, J. M. (2002). *Econometric Analysis of Cross Section and Panel Data.* Cambridge, MA: MIT Press.",
];
for (const ref of refs) body.push(new Paragraph({ children: runs(ref), spacing: { after: 60 }, indent: { left: 360, hanging: 360 } }));

const footnoteText = `Unweighted logit on the analysis sample: LR χ²(1) = ${f1(D.LR_fam.chi2)}; model-based Wald χ²(1) = ${f1(D.Wald_fam_model)}; PSU-clustered Wald χ²(1) = ${f1(D.Wald_fam_cluster)}. Survey-weighted design-based ${Fstr(T.fam)}. The LR test of the employment and economic block gives χ²(4) = ${f2(D.LR_mediators.chi2)} (p ${pv(D.LR_mediators.p)}). Unweighted statistics ignore the sampling design and are reported for comparison only.`;

const doc = new Document({
  creator: "Pavle Bliadze, Nika Chaduneli",
  title: "Family Ties Abroad and Willingness to Migrate Temporarily: Evidence from Georgia",
  styles: {
    default: { document: { run: { font: FONT, size: 22 } } },
    paragraphStyles: [{ id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
      run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true } }],
  },
  footnotes: { 1: { children: [new Paragraph({ children: [new TextRun({ text: footnoteText, font: FONT, size: 18 })] })] } },
  sections: [{
    properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } },
    children: body,
  }],
});

fs.mkdirSync(path.dirname(OUTFILE), { recursive: true });
Packer.toBuffer(doc).then((buf) => {
  fs.writeFileSync(OUTFILE, buf);
  // rough length estimate (no renderer available on this machine)
  const words = body.length;
  console.log("written", OUTFILE);
});

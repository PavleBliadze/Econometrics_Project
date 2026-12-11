*==============================================================================*
* Project : Family Ties Abroad and Willingness to Migrate Temporarily:
*           Evidence from Georgia (Caucasus Barometer 2024)
* Authors : Pavle Bliadze, Nika Chaduneli
* Course  : Advanced Econometrics, ISET MA in Economics (Prof. Karine Torosyan)
* Date    : 11 December 2026
* Data    : CRRC Caucasus Barometer 2024, Georgia (CB_2024_Georgia_dataset.dta)
*           https://caucasusbarometer.org/downloads/attachments/3f922be98eb45abb260673bc7f349a7f
*           (listed at https://caucasusbarometer.org/en/surveys/cb/)
* Purpose : Reproduces every number, table and figure in the paper.
*           The sections follow the paper: 2 Data, 3 Methodology, 4 Results,
*           5 Robustness and heterogeneity.
* Output  : output/table1.rtf, table2.rtf, table3.rtf, fig1.png, project_log.log
*==============================================================================*

version 17
clear all
set more off
capture log close

*--- Change only this line --------------------------------------------------*
global root "C:/Users/pavle.bliadze/Desktop/Econ_Proj"

capture mkdir "$root/output"
capture mkdir "$root/data/clean"
log using "$root/output/project_log.log", replace text

*==============================================================================*
* 0. Packages
*    The only user-written package is estout (esttab), which exports tables to Word.
*==============================================================================*
capture which esttab
if _rc ssc install estout, replace

*==============================================================================*
* 1. Load the raw data (never overwritten)
*==============================================================================*
use "$root/data/raw/CB_2024_Georgia_dataset.dta", clear
assert _N == 1509
describe MIGSHRT FAMCLAB RESPAGE RESPSEX RESPEDU SETTYPE ETHNIC EMPLSIT_1 ///
         ECONSTN HHSIZE INCSOUAB KNOWENG INDWT PSU SUBSTRATUM NPSUSS NHHPSU NADHH

*==============================================================================*
* 2. Cleaning and variable construction  (paper Section 2)
*    CB special codes: -1 DK, -2 refused, -3 interviewer error, -7 legal skip,
*    -9 break-off. -5 is an item-specific substantive answer, and ETHNIC 999
*    ("Other ethnicity") is a real category. Codes are therefore recoded
*    variable by variable, never with a blanket mvdecode.
*==============================================================================*

* Inspect the raw distributions, including the special codes
foreach v in MIGSHRT FAMCLAB RESPSEX RESPEDU SETTYPE ETHNIC EMPLSIT_1 ECONSTN INCSOUAB KNOWENG {
    tab `v', missing
}
summarize RESPAGE HHSIZE INDWT

* Dependent variable: willing to leave Georgia for a certain period (1/0)
gen mig = MIGSHRT if inlist(MIGSHRT, 0, 1)        // DK (-1) and refusal (-2) -> missing
label define yesno 0 "No" 1 "Yes"
label values mig yesno
label var mig "Willing to leave temporarily"

* Key regressor: a family member or close relative currently lives abroad (1/0)
gen fam = FAMCLAB if inlist(FAMCLAB, 0, 1)
label define famlbl 0 "No relative abroad" 1 "Relative abroad"
label values fam famlbl
label var fam "Relative abroad"

* Age, centred at 45 and measured in decades, so the quadratic is well scaled
assert inrange(RESPAGE, 18, 92)
gen age10 = (RESPAGE - 45)/10
label var age10 "Age (per 10 years, centred at 45)"

* Sex
assert inlist(RESPSEX, 1, 2)
gen female = (RESPSEX == 2)
label values female yesno
label var female "Female"

* Education: 3 groups. Group 3 includes incomplete higher education
* (RESPEDU = 6), so it is labelled "some higher or more", not "tertiary".
assert inrange(RESPEDU, 1, 8)
recode RESPEDU (1/4 = 1 "Secondary or less") (5 = 2 "Secondary technical") ///
               (6/8 = 3 "Some higher or more"), gen(edu)
label var edu "Education"

* Settlement type (also the first-level stratum)
assert inlist(SETTYPE, 1, 2, 3)
gen settype = SETTYPE
label define settype 1 "Capital" 2 "Other urban" 3 "Rural"
label values settype settype
label var settype "Settlement type"

* Ethnic minority: anyone who does not identify as Georgian (999 "other" included)
assert inlist(ETHNIC, 1, 2, 3, 4, 5, 6, 999)
gen minority = (ETHNIC != 3)
label values minority yesno
label var minority "Ethnic minority"

* Employment: working (5) or self-employed (6). HAVEJOB does not exist in the file.
gen employed = inlist(EMPLSIT_1, 5, 6) if inrange(EMPLSIT_1, 1, 7)   // -1/-2/-3 -> missing
label values employed yesno
label var employed "Employed"

* Household economic situation: the top two categories are pooled (only 53 cases
* in category 5); categories 1 and 2 are kept separate because they differ substantively.
gen econ = ECONSTN if inrange(ECONSTN, 1, 5)
replace econ = 4 if econ == 5
label define econ 1 "Not enough for food" 2 "Food only" 3 "Food and clothes" ///
                  4 "Durables or better"
label values econ econ
label var econ "Household economic situation"

* Household size (no missing values)
assert inrange(HHSIZE, 1, 10)
gen hhsize = HHSIZE
label var hhsize "Household size"

* Robustness variables
gen remit = INCSOUAB if inlist(INCSOUAB, 0, 1)      // HH income from relatives/friends abroad
label values remit yesno
label var remit "Household receives money from abroad"

gen eng = .
replace eng = 1 if KNOWENG == 1
replace eng = 2 if KNOWENG == 2
replace eng = 3 if inlist(KNOWENG, 3, 4)            // DK (-1) and refusal (-2) stay missing
label define eng 1 "None" 2 "Beginner" 3 "Intermediate or advanced"
label values eng eng
label var eng "English skill"

* Checks on the constructed variables
foreach v in mig fam female edu settype minority employed econ remit eng {
    tab `v', missing
}
assert inlist(mig, 0, 1, .) & inlist(fam, 0, 1, .) & inlist(employed, 0, 1, .)

*==============================================================================*
* 3. Sample flow  (paper Section 2, Table 1 notes)
*    Incomplete cases are flagged, not dropped, so that the survey design stays
*    complete for subpopulation variance estimation.
*==============================================================================*
count                                               // 1,509
count if !missing(mig)                              // 1,480
count if !missing(mig, fam)                         // 1,478
count if !missing(mig, fam, employed)               // 1,464
gen byte insample = !missing(mig, fam, age10, female, edu, settype, minority, ///
                             employed, econ, hhsize)
count if insample                                   // 1,424
gen byte insample_rem = insample & !missing(remit)  // 1,418
gen byte insample_eng = insample & !missing(eng)    // 1,371

save "$root/data/clean/cb2024ge_clean.dta", replace

*==============================================================================*
* 4. Survey design  (CRRC's recommended syntax for individual-level analysis)
*==============================================================================*
svyset PSU [pweight=INDWT], strata(SUBSTRATUM) fpc(NPSUSS) singleunit(certainty) ///
       || ID, fpc(NHHPSU) || _n, fpc(NADHH)
svydescribe

*==============================================================================*
* 5. Descriptive statistics  (Table 1)
*==============================================================================*
* Panel A: weighted means and shares for every analysis variable
tab edu,     gen(edu_)
tab settype, gen(set_)
tab econ,    gen(econ_)
local descvars mig fam RESPAGE female edu_1 edu_2 edu_3 set_1 set_2 set_3 ///
               minority employed econ_1 econ_2 econ_3 econ_4 hhsize
eststo clear
eststo d_w: svy, subpop(insample): mean `descvars'
eststo d_u: estpost summarize `descvars' if insample
esttab d_w d_u using "$root/output/table1.rtf", replace ///
    cells("b(fmt(3) pattern(1 0)) se(fmt(3) pattern(1 0)) mean(fmt(3) pattern(0 1)) min(pattern(0 1)) max(pattern(0 1))") ///
    mtitles("Weighted (svy)" "Unweighted") label nonumbers ///
    title("Table 1. Descriptive statistics, analysis sample (N = 1,424)")

* Panel B: weighted share willing to leave, by group
gen agegrp = cond(RESPAGE <= 34, 1, cond(RESPAGE <= 54, 2, 3))
label define agegrp 1 "18-34" 2 "35-54" 3 "55+"
label values agegrp agegrp
foreach g in fam agegrp minority settype {
    svy, subpop(insample): mean mig, over(`g')
}

* Outcome distribution in the full sample, including DK and refusals (weighted)
tab MIGSHRT [aweight=INDWT]                         // weighted shares (aweights for display only)
tab MIGSHRT

*==============================================================================*
* 6. Main model  (paper Sections 3-4, Table 2)
*    Survey-weighted logit (pseudo-ML) with linearized standard errors.
*==============================================================================*
global X "i.fam c.age10##c.age10 i.female i.edu i.settype i.minority i.employed i.econ c.hhsize"

svy, subpop(insample): logit mig $X
estimates store main

* Design-adjusted Wald tests (LR tests are not valid after svy)
test 1.fam
test c.age10#c.age10
testparm i.edu
testparm i.settype
testparm i.econ
testparm i.employed i.econ                 // employment + economic block

* Average marginal effects: discrete changes for the factor variables, and an
* average derivative for age that includes the squared term
margins, dydx(*) post
estimates store main_ame

esttab main main_ame using "$root/output/table2.rtf", replace ///
    b(3) se(3) star(* 0.10 ** 0.05 *** 0.01) label nobaselevels ///
    mtitles("Coefficient" "AME") ///
    title("Table 2. Survey-weighted logit of willingness to leave Georgia temporarily") ///
    addnotes("Linearized SEs in parentheses; CRRC design (strata, PSUs, fpc); subpopulation N = 1,424.")

*==============================================================================*
* 7. Comparison models and robustness  (paper Section 5, Table 3)
*    Each row reports the AME of fam; every comparison uses a common sample.
*==============================================================================*
* (1) main
estimates restore main
margins, dydx(fam) post
estimates store r1

* (2) without the employment and economic controls (possible consequences of family migration)
svy, subpop(insample): logit mig i.fam c.age10##c.age10 i.female i.edu i.settype i.minority c.hhsize
margins, dydx(fam) post
estimates store r2

* (3) probit
svy, subpop(insample): probit mig $X
margins, dydx(*)
margins, dydx(fam) post
estimates store r3

* (4) linear probability model (comparison only)
svy, subpop(insample): regress mig $X
margins, dydx(fam) post
estimates store r4

* (5) unweighted logit, PSU-clustered SEs
logit mig $X if insample, vce(cluster PSU)
margins, dydx(fam) post
estimates store r5

* (6) remittance receipt, compared on its common sample
svy, subpop(insample_rem): logit mig $X
margins, dydx(fam) post
estimates store r6a
svy, subpop(insample_rem): logit mig $X i.remit
margins, dydx(fam remit)
margins, dydx(fam) post
estimates store r6b

* (7) English skill, compared on its common sample
svy, subpop(insample_eng): logit mig $X
margins, dydx(fam) post
estimates store r7a
svy, subpop(insample_eng): logit mig $X i.eng
testparm i.eng
margins, dydx(fam) post
estimates store r7b

esttab r1 r2 r3 r4 r5 r6a r6b r7a r7b using "$root/output/table3.rtf", replace ///
    keep(1.fam) cells("b(star fmt(3)) se(par fmt(3)) ci(par fmt(3))") ///
    star(* 0.10 ** 0.05 *** 0.01) ///
    mtitles("Main" "No econ." "Probit" "LPM" "Unweighted" "Remit. sample" "+Remit." "Eng. sample" "+English") ///
    title("Table 3. Average marginal effect of having a relative abroad across specifications")

*==============================================================================*
* 8. Heterogeneity by ethnicity (exploratory; paper Section 5, Figure 1B)
*==============================================================================*
tab mig fam if insample & minority == 1             // small cells: report as exploratory
svy, subpop(insample): logit mig i.fam##i.minority c.age10##c.age10 i.female i.edu ///
     i.settype i.employed i.econ c.hhsize
margins, dydx(fam) over(minority)                   // AME of fam within each group
margins, dydx(fam) over(r.minority)                 // difference between the two within-group AMEs
margins fam#minority
* Build panel B from the margins results so that the bars sit side by side, with
* ethnicity on the x-axis (marginsplot would draw the two series on top of each other).
* r(table) rows, in order: fam0#min0, fam0#min1, fam1#min0, fam1#min1
matrix M = r(table)'
preserve
clear
svmat M, names(col)
gen fam      = inlist(_n, 3, 4)
gen minority = inlist(_n, 2, 4)
gen xpos     = 3*minority + fam                      // 0,1 = Georgian; 3,4 = minority
twoway (bar b xpos if fam == 0, barwidth(0.9) color(gs12)) ///
       (bar b xpos if fam == 1, barwidth(0.9) color(gs6))  ///
       (rcap ll ul xpos, lcolor(black)),                    ///
       xlabel(0.5 "Ethnic Georgian" 3.5 "Ethnic minority", noticks) xtitle("") ///
       ylabel(0(0.2)1) ytitle("Pr(willing to leave temporarily)")              ///
       legend(order(1 "No relative abroad" 2 "Relative abroad") rows(1))       ///
       title("B. By ethnicity (interaction model)") name(figB, replace)
restore

*==============================================================================*
* 9. Figure 1A: adjusted probability by age and relative abroad (main model)
*==============================================================================*
estimates restore main
margins fam, at(age10 = (-2.5(0.5)3.5))             // ages 20 to 80
marginsplot, recastci(rarea) title("A. By age and relative abroad") ///
    xlabel(-2.5 "20" -1.5 "30" -0.5 "40" 0.5 "50" 1.5 "60" 2.5 "70" 3.5 "80") ///
    xtitle("Age") ytitle("Pr(willing to leave temporarily)") ylabel(0(0.2)1) name(figA, replace)
graph combine figA figB, cols(2) xsize(9) ysize(3.6)
graph export "$root/output/fig1.png", replace width(1800)

*==============================================================================*
* 10. Unweighted ML diagnostics (labelled as unweighted in the paper)
*     lrtest, linktest, estat classification and lroc do not run after svy, so
*     they use a plain logit on the same sample, with the default VCE.
*==============================================================================*
logit mig $X if insample
estimates store full_u
estat classification
lroc, nograph
display "McFadden pseudo-R2 = " e(r2_p)
test 1.fam                                          // model-based Wald for fam

logit mig c.age10##c.age10 i.female i.edu i.settype i.minority i.employed i.econ c.hhsize if insample
estimates store nofam_u
lrtest full_u nofam_u                               // LR test for fam

logit mig i.fam c.age10##c.age10 i.female i.edu i.settype i.minority c.hhsize if insample
estimates store nomed_u
lrtest full_u nomed_u                               // LR test for employment + economic block

logit mig $X if insample, vce(cluster PSU)
test 1.fam                                          // cluster-robust Wald for fam

logit mig $X if insample
linktest

log close
*============================== end of file ===================================*

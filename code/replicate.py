"""
replicate.py -- Python mirror of code/project.do
Project: Family ties abroad and willingness to migrate temporarily from Georgia (CB 2024)
Authors: Pavle Bliadze, Nika Chaduneli

Purpose: Stata is not available on the machine where the paper was drafted. This
script reproduces, step by step, the estimates that project.do produces in Stata,
so that the paper can be drafted. The Stata do-file remains the official
replication file; its output should be compared with output/tables.md.

Survey variance: Taylor linearization for CRRC's multistage design, as in Stata's
svyset PSU [pw=INDWT], strata(SUBSTRATUM) fpc(NPSUSS) singleunit(certainty)
       || ID, fpc(NHHPSU) || _n, fpc(NADHH)
Stage 1 (PSUs within substrata, fpc NPSUSS) plus stage 2 (households within PSUs, fpc
NHHPSU), weighted by the stage-1 sampling fraction. Stage 3 (one adult per household) is a
single unit, so it is treated as certain and adds nothing. Subpopulation estimation
keeps every PSU in the design and sets scores outside the analysis sample to zero.

Run:  py -E -P code/replicate.py   (from the project root)
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
import statsmodels.api as sm
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "CB_2024_Georgia_dataset.dta"
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)

# ----------------------------------------------------------------------------
# 1. Load
# ----------------------------------------------------------------------------
raw = pd.read_stata(RAW, convert_categoricals=False)
df = raw.copy()
assert len(df) == 1509


def to_missing(s, codes):
    """Set the listed special codes to missing (selective recode)."""
    return s.where(~s.isin(codes)).astype(float)


# ----------------------------------------------------------------------------
# 2. Cleaning and construction (mirrors section 3 of project.do)
# ----------------------------------------------------------------------------
df["mig"] = to_missing(df.MIGSHRT, [-1, -2])            # 1 yes, 0 no
df["fam"] = to_missing(df.FAMCLAB, [-1, -2])            # 1 yes, 0 no
df["permanent"] = to_missing(df.EMIGRAT, [-1, -2])
assert df.RESPAGE.between(18, 92).all()
df["age10"] = (df.RESPAGE - 45) / 10
df["female"] = (df.RESPSEX == 2).astype(float)
assert df.RESPEDU.between(1, 8).all()
df["edu"] = np.select([df.RESPEDU.between(1, 4), df.RESPEDU == 5, df.RESPEDU.between(6, 8)],
                      [1, 2, 3], np.nan)
assert df.SETTYPE.isin([1, 2, 3]).all()
df["settype"] = df.SETTYPE.astype(float)
assert df.ETHNIC.isin([1, 2, 3, 4, 5, 6, 999]).all()
df["minority"] = (df.ETHNIC != 3).astype(float)         # 999 'other' counts as minority
emp = to_missing(df.EMPLSIT_1, [-1, -2, -3])
df["employed"] = np.where(emp.isna(), np.nan, emp.isin([5, 6]).astype(float))
econ = to_missing(df.ECONSTN, [-1, -2])
df["econ"] = np.where(econ.isna(), np.nan, np.minimum(econ, 4))
assert df.HHSIZE.between(1, 10).all()
df["hhsize"] = df.HHSIZE.astype(float)
df["remit"] = to_missing(df.INCSOUAB, [-1, -2, -3, -7, -9])
eng = to_missing(df.KNOWENG, [-1, -2])
df["eng"] = np.select([eng == 1, eng == 2, eng >= 3], [1, 2, 3], np.nan)

# ----------------------------------------------------------------------------
# 3. Sample flow
# ----------------------------------------------------------------------------
flow = [("All respondents", len(df))]
m = df.mig.notna(); flow.append(("Valid answer on MIGSHRT", int(m.sum())))
m &= df.fam.notna(); flow.append(("... and valid FAMCLAB", int(m.sum())))
m &= df.employed.notna(); flow.append(("... and valid employment status", int(m.sum())))
m &= df.econ.notna(); flow.append(("... and valid household economic situation", int(m.sum())))
df["insample"] = m

# ----------------------------------------------------------------------------
# 4. Survey design helpers
# ----------------------------------------------------------------------------
W = df.INDWT.to_numpy(float)
STRATA = df.SUBSTRATUM.to_numpy()
PSU = df.PSU.to_numpy()
NPSUSS = df.NPSUSS.to_numpy(float)
NHHPSU = df.NHHPSU.to_numpy(float)
strata_ids = np.unique(STRATA)
n_psu_total = len(np.unique(PSU))
DF_DESIGN = n_psu_total - len(strata_ids)                # d = #PSU - #strata


def design_meat(z):
    """Stratified between-PSU variance of score totals, with first-stage fpc. z: (n, k)."""
    k = z.shape[1]
    G = np.zeros((k, k))
    for h in strata_ids:
        idx = STRATA == h
        psus = PSU[idx]
        tot = pd.DataFrame(z[idx]).groupby(psus).sum().to_numpy()
        nh = tot.shape[0]
        fh = nh / NPSUSS[idx][0]
        dev = tot - tot.mean(axis=0)
        G += (1 - fh) * nh / (nh - 1) * dev.T @ dev
        # stage 2: households (one row each; ID is unique) within each PSU of this stratum
        for j in np.unique(psus):
            jj = idx & (PSU == j)
            nhh = int(jj.sum())
            if nhh > 1:                       # a single household is treated as certain
                f2 = nhh / NHHPSU[jj][0]
                dev2 = z[jj] - z[jj].mean(axis=0)
                G += fh * (1 - f2) * nhh / (nhh - 1) * dev2.T @ dev2
    return G


def tcrit():
    return stats.t.ppf(0.975, DF_DESIGN)


# ----------------------------------------------------------------------------
# 5. Design matrices
# ----------------------------------------------------------------------------
BASE_TERMS = [("fam", "bin"), ("age10", "quad"), ("female", "bin"), ("edu", "cat", [1, 2, 3]),
              ("settype", "cat", [1, 2, 3]), ("minority", "bin")]
MED_TERMS = [("employed", "bin"), ("econ", "cat", [1, 2, 3, 4])]
HH_TERMS = [("hhsize", "cont")]
FULL = BASE_TERMS + MED_TERMS + HH_TERMS
REDUCED = BASE_TERMS + HH_TERMS
LABELS = {"fam": "Relative abroad", "age10": "Age (per 10 years)", "age10^2": "Age squared",
          "female": "Female", "edu=2": "Education: secondary technical",
          "edu=3": "Education: some higher or more", "settype=2": "Settlement: other urban",
          "settype=3": "Settlement: rural", "minority": "Ethnic minority",
          "employed": "Employed", "econ=2": "Economic situation: food only",
          "econ=3": "Economic situation: food and clothes",
          "econ=4": "Economic situation: durables or better",
          "hhsize": "Household size", "remit": "Household receives money from abroad",
          "eng=2": "English: beginner", "eng=3": "English: intermediate or advanced",
          "fam#minority": "Relative abroad x minority", "_cons": "Constant"}


def build_X(d, terms, inter=False):
    cols, names = [np.ones(len(d))], ["_cons"]
    for t in terms:
        v, kind = t[0], t[1]
        x = d[v].to_numpy(float)
        if kind in ("bin", "cont"):
            cols.append(x); names.append(v)
        elif kind == "quad":
            cols += [x, x ** 2]; names += [v, v + "^2"]
        elif kind == "cat":
            for lvl in t[2][1:]:
                cols.append((x == lvl).astype(float)); names.append(f"{v}={lvl}")
    if inter:
        cols.append(d["fam"].to_numpy(float) * d["minority"].to_numpy(float))
        names.append("fam#minority")
    return np.column_stack(cols), names


# ----------------------------------------------------------------------------
# 6. Estimators: weighted ML (pseudo-likelihood) plus linearized survey variance
# ----------------------------------------------------------------------------
def cdf(link, xb):
    if link == "logit":
        return 1 / (1 + np.exp(-xb))
    if link == "probit":
        return stats.norm.cdf(xb)
    return xb


def pdf(link, xb):
    if link == "logit":
        p = 1 / (1 + np.exp(-xb)); return p * (1 - p)
    if link == "probit":
        return stats.norm.pdf(xb)
    return np.ones_like(xb)


def scores(link, b, X, y):
    xb = X @ b
    if link == "logit":
        return (y - cdf("logit", xb))[:, None] * X
    if link == "probit":
        P = np.clip(stats.norm.cdf(xb), 1e-12, 1 - 1e-12)
        return ((y - P) * stats.norm.pdf(xb) / (P * (1 - P)))[:, None] * X
    return (y - xb)[:, None] * X


def fit(link, terms, sample, weighted=True, inter=False):
    d = df[sample]
    X, names = build_X(d, terms, inter)
    y = d.mig.to_numpy(float)
    w = W[sample.to_numpy()] if weighted else np.ones(len(d))
    if link == "lpm":
        D = X.T @ (w[:, None] * X)
        b = np.linalg.solve(D, X.T @ (w * y))
    else:
        b = np.zeros(X.shape[1])
        for _ in range(100):
            g = (w[:, None] * scores(link, b, X, y)).sum(0)
            if link == "logit":
                p = cdf("logit", X @ b)
                H = X.T @ ((w * p * (1 - p))[:, None] * X)
            else:  # numerical observed information for probit
                H = np.zeros((len(b), len(b)))
                for j in range(len(b)):
                    e = np.zeros(len(b)); e[j] = 1e-6
                    H[:, j] = -((w[:, None] * scores(link, b + e, X, y)).sum(0)
                                - (w[:, None] * scores(link, b - e, X, y)).sum(0)) / 2e-6
            step = np.linalg.solve(H, g)
            b = b + step
            if np.max(np.abs(step)) < 1e-10:
                break
        D = H
    Dinv = np.linalg.inv(D)
    z = np.zeros((len(df), len(b)))
    z[sample.to_numpy()] = w[:, None] * scores(link, b, X, y)
    if weighted:
        V = Dinv @ design_meat(z) @ Dinv
    else:  # unweighted, PSU-clustered; Stata's ML cluster VCE uses only the G/(G-1) correction
        tot = pd.DataFrame(z).groupby(PSU).sum().to_numpy()
        G = len(tot) / (len(tot) - 1) * tot.T @ tot
        V = Dinv @ G @ Dinv
    return dict(link=link, b=b, V=V, names=names, terms=terms, sample=sample, w=w,
                inter=inter, weighted=weighted, N=int(sample.sum()))


def wald(res, names_test):
    idx = [res["names"].index(n) for n in names_test]
    b, V = res["b"][idx], res["V"][np.ix_(idx, idx)]
    Wst = float(b @ np.linalg.solve(V, b))
    k = len(idx)
    if res["weighted"]:
        F = (DF_DESIGN - k + 1) / (DF_DESIGN * k) * Wst
        return dict(F=F, df1=k, df2=DF_DESIGN - k + 1, p=float(stats.f.sf(F, k, DF_DESIGN - k + 1)))
    return dict(chi2=Wst, df=k, p=float(stats.chi2.sf(Wst, k)))


def X_at(res, **setv):
    d = df[res["sample"]].copy()
    for k, v in setv.items():
        d[k] = v
    return build_X(d, res["terms"], res["inter"])[0]


def avg_pred(res, mask=None, **setv):
    """Weighted average predicted probability with all other covariates as observed."""
    X = X_at(res, **setv)
    w = res["w"] if mask is None else res["w"] * mask
    val = float(w @ cdf(res["link"], X @ res["b"]) / w.sum())
    grad = (w * pdf(res["link"], X @ res["b"])) @ X / w.sum()
    return val, grad


def inference(val, grad, res):
    se = float(np.sqrt(grad @ res["V"] @ grad))
    if res["weighted"]:
        tc, p = tcrit(), float(2 * stats.t.sf(abs(val / se), DF_DESIGN))
    else:
        tc, p = 1.96, float(2 * stats.norm.sf(abs(val / se)))
    return dict(est=val, se=se, lo=val - tc * se, hi=val + tc * se, p=p)


def dchange(res, var, lvl1, lvl0, mask=None):
    v1, g1 = avg_pred(res, mask, **{var: lvl1})
    v0, g0 = avg_pred(res, mask, **{var: lvl0})
    return v1 - v0, g1 - g0


def ame_age(res):
    """Average derivative with respect to age10 (per 10 years), numerical gradient in b."""
    X = build_X(df[res["sample"]], res["terms"], res["inter"])[0]
    ia, iq = res["names"].index("age10"), res["names"].index("age10^2")
    a = df.loc[res["sample"], "age10"].to_numpy()

    def f(b):
        return float(res["w"] @ (pdf(res["link"], X @ b) * (b[ia] + 2 * b[iq] * a)) / res["w"].sum())
    val = f(res["b"])
    grad = np.array([(f(res["b"] + e) - f(res["b"] - e)) / 2e-6 for e in np.eye(len(res["b"])) * 1e-6])
    return val, grad


def all_ames(res):
    out = {}
    for t in res["terms"]:
        v, kind = t[0], t[1]
        if kind == "bin":
            out[v] = inference(*dchange(res, v, 1.0, 0.0), res)
        elif kind == "cat":
            for lvl in t[2][1:]:
                out[f"{v}={lvl}"] = inference(*dchange(res, v, float(lvl), float(t[2][0])), res)
        elif kind == "quad":
            out[v] = inference(*ame_age(res), res)
        elif kind == "cont":
            X = build_X(df[res["sample"]], res["terms"], res["inter"])[0]
            j = res["names"].index(v)
            def f(b, X=X, j=j):
                return float(res["w"] @ (pdf(res["link"], X @ b) * b[j]) / res["w"].sum())
            grad = np.array([(f(res["b"] + e) - f(res["b"] - e)) / 2e-6
                             for e in np.eye(len(res["b"])) * 1e-6])
            out[v] = inference(f(res["b"]), grad, res)
    return out


def coef_table(res):
    tc = tcrit() if res["weighted"] else 1.96
    se = np.sqrt(np.diag(res["V"]))
    rows = {}
    for n, b, s in zip(res["names"], res["b"], se):
        p = 2 * stats.t.sf(abs(b / s), DF_DESIGN) if res["weighted"] else 2 * stats.norm.sf(abs(b / s))
        rows[n] = dict(b=float(b), se=float(s), p=float(p), OR=float(np.exp(b)))
    return rows


# ----------------------------------------------------------------------------
# 7. Descriptive statistics (Table 1)
# ----------------------------------------------------------------------------
def svy_mean(y, mask):
    """Weighted mean over a subpopulation with a linearized SE (as svy, subpop(): mean)."""
    mk = mask.to_numpy() & ~np.isnan(y)
    w = W * mk
    yy = np.nan_to_num(y)
    mu = float(w @ yy / w.sum())
    z = (w * (yy - mu) / w.sum())[:, None]
    return mu, float(np.sqrt(design_meat(z)[0, 0]))


S = df.insample
desc_rows = []
def add_desc(label, series):
    y = series.to_numpy(float)
    mu, se = svy_mean(y, S)
    sub = series[S]
    desc_rows.append(dict(var=label, wmean=mu, se=se, umean=float(sub.mean()),
                          min=float(sub.min()), max=float(sub.max()), n=int(sub.notna().sum())))

add_desc("Willing to leave temporarily (MIGSHRT)", df.mig)
add_desc("Relative abroad (FAMCLAB)", df.fam)
add_desc("Age in years (RESPAGE)", df.RESPAGE.astype(float))
add_desc("Female", df.female)
for lvl, lab in [(1, "Education: secondary or less"), (2, "Education: secondary technical"),
                 (3, "Education: some higher or more")]:
    add_desc(lab, (df.edu == lvl).astype(float))
for lvl, lab in [(1, "Settlement: capital"), (2, "Settlement: other urban"), (3, "Settlement: rural")]:
    add_desc(lab, (df.settype == lvl).astype(float))
add_desc("Ethnic minority", df.minority)
add_desc("Employed", df.employed)
for lvl, lab in [(1, "Economic situation: not enough for food"), (2, "Economic situation: food only"),
                 (3, "Economic situation: food and clothes"),
                 (4, "Economic situation: durables or better")]:
    add_desc(lab, (df.econ == lvl).astype(float))
add_desc("Household size", df.hhsize)

# willingness by group (panel B)
age_grp = pd.cut(df.RESPAGE, [17, 34, 54, 120], labels=["18-34", "35-54", "55+"])
groups = {"Relative abroad: no": df.fam == 0, "Relative abroad: yes": df.fam == 1,
          "Age 18-34": age_grp == "18-34", "Age 35-54": age_grp == "35-54", "Age 55+": age_grp == "55+",
          "Ethnic Georgian": df.minority == 0, "Ethnic minority": df.minority == 1,
          "Capital": df.settype == 1, "Other urban": df.settype == 2, "Rural": df.settype == 3}
by_group = []
for lab, g in groups.items():
    mu, se = svy_mean(df.mig.to_numpy(float), S & g)
    by_group.append(dict(group=lab, share=mu, se=se, n=int((S & g).sum())))

# outcome distribution in the full sample, including DK/refusal
dist = {}
for code, lab in [(1, "Yes"), (0, "No"), (-1, "Don't know"), (-2, "Refuse to answer")]:
    msk = df.MIGSHRT == code
    dist[lab] = dict(n=int(msk.sum()), wshare=float(W[msk].sum() / W.sum()))
famdist = {lab: int((df.FAMCLAB == c).sum()) for c, lab in [(1, "Yes"), (0, "No"), (-1, "DK"), (-2, "RA")]}

# ----------------------------------------------------------------------------
# 8. Main models (Table 2)
# ----------------------------------------------------------------------------
main = fit("logit", FULL, S)
main_coef = coef_table(main)
main_ame = all_ames(main)
tests = {
    "fam": wald(main, ["fam"]),
    "age_squared": wald(main, ["age10^2"]),
    "education": wald(main, ["edu=2", "edu=3"]),
    "settlement": wald(main, ["settype=2", "settype=3"]),
    "economic_situation": wald(main, ["econ=2", "econ=3", "econ=4"]),
    "employment_and_economic_block": wald(main, ["employed", "econ=2", "econ=3", "econ=4"]),
}
reduced = fit("logit", REDUCED, S)
probit = fit("probit", FULL, S)
lpm = fit("lpm", FULL, S)
unw = fit("logit", FULL, S, weighted=False)

# ----------------------------------------------------------------------------
# 9. Robustness (Table 3): AME of fam across specifications
# ----------------------------------------------------------------------------
def fam_ame(res):
    return inference(*dchange(res, "fam", 1.0, 0.0), res)

S_rem = S & df.remit.notna()
S_eng = S & df.eng.notna()
main_rem = fit("logit", FULL, S_rem)
with_rem = fit("logit", FULL + [("remit", "bin")], S_rem)
main_eng = fit("logit", FULL, S_eng)
with_eng = fit("logit", FULL + [("eng", "cat", [1, 2, 3])], S_eng)
robust = [
    ("(1) Main: survey logit, full controls", fam_ame(main), main["N"]),
    ("(2) Survey logit without employment and economic situation", fam_ame(reduced), reduced["N"]),
    ("(3) Survey probit, full controls", fam_ame(probit), probit["N"]),
    ("(4) Survey linear probability model, full controls", fam_ame(lpm), lpm["N"]),
    ("(5) Unweighted logit, PSU-clustered SE", fam_ame(unw), unw["N"]),
    ("(6a) Main model on remittance sample", fam_ame(main_rem), main_rem["N"]),
    ("(6b) ... adding remittance receipt (INCSOUAB)", fam_ame(with_rem), with_rem["N"]),
    ("(7a) Main model on English-skill sample", fam_ame(main_eng), main_eng["N"]),
    ("(7b) ... adding English skill (KNOWENG)", fam_ame(with_eng), with_eng["N"]),
]
remit_ame = inference(*dchange(with_rem, "remit", 1.0, 0.0), with_rem)
eng_test = wald(with_eng, ["eng=2", "eng=3"])
probit_ames = all_ames(probit)
lpm_ames = all_ames(lpm)

# ----------------------------------------------------------------------------
# 10. Heterogeneity: fam x minority (exploratory)
# ----------------------------------------------------------------------------
inter = fit("logit", FULL, S, inter=True)
inter_coef = coef_table(inter)["fam#minority"]
maj = (df.loc[S, "minority"] == 0).to_numpy().astype(float)
mino = 1 - maj
dc_maj, g_maj = dchange(inter, "fam", 1.0, 0.0, mask=maj)
dc_min, g_min = dchange(inter, "fam", 1.0, 0.0, mask=mino)
het = dict(majority=inference(dc_maj, g_maj, inter), minority=inference(dc_min, g_min, inter),
           difference=inference(dc_min - dc_maj, g_min - g_maj, inter), interaction_coef=inter_coef)
cell = pd.crosstab([df.loc[S, "minority"], df.loc[S, "fam"]], df.loc[S, "mig"])
het["cells"] = {f"minority={int(a)},fam={int(b)}": dict(no=int(r[0.0]), yes=int(r[1.0]))
                for (a, b), r in cell.iterrows()}
pred_cells = {}
for mval, mlab in [(0.0, "Ethnic Georgian"), (1.0, "Ethnic minority")]:
    for fval, flab in [(0.0, "No relative abroad"), (1.0, "Relative abroad")]:
        v, g = avg_pred(inter, minority=mval, fam=fval)
        pred_cells[f"{mlab}|{flab}"] = inference(v, g, inter)

# ----------------------------------------------------------------------------
# 11. Unweighted diagnostics (labelled as such in the paper)
# ----------------------------------------------------------------------------
Xu, names_u = build_X(df[S], FULL)
yu = df.loc[S, "mig"].to_numpy()
lg = sm.Logit(yu, Xu).fit(disp=0)
j = names_u.index("fam")
lg_nofam = sm.Logit(yu, np.delete(Xu, j, axis=1)).fit(disp=0)
med_idx = [names_u.index(n) for n in ["employed", "econ=2", "econ=3", "econ=4"]]
lg_nomed = sm.Logit(yu, np.delete(Xu, med_idx, axis=1)).fit(disp=0)
phat = lg.predict(Xu)
xb = Xu @ lg.params
link = sm.Logit(yu, sm.add_constant(np.column_stack([xb, xb ** 2]))).fit(disp=0)
ranks = stats.rankdata(phat)
n1, n0 = yu.sum(), len(yu) - yu.sum()
auc = (ranks[yu == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)
diag = dict(
    N=int(len(yu)), loglik=float(lg.llf), pseudo_r2=float(lg.prsquared),
    LR_fam=dict(chi2=float(2 * (lg.llf - lg_nofam.llf)), df=1,
                p=float(stats.chi2.sf(2 * (lg.llf - lg_nofam.llf), 1))),
    Wald_fam_model=float((lg.params[j] / lg.bse[j]) ** 2),
    Wald_fam_cluster=wald(unw, ["fam"])["chi2"],   # same G/(G-1) cluster VCE as Stata
    Wald_fam_survey_F=tests["fam"]["F"],
    LR_mediators=dict(chi2=float(2 * (lg.llf - lg_nomed.llf)), df=4,
                      p=float(stats.chi2.sf(2 * (lg.llf - lg_nomed.llf), 4))),
    linktest_hatsq=dict(b=float(link.params[2]), p=float(link.pvalues[2])),
    correctly_classified=float(((phat >= 0.5) == (yu == 1)).mean()),
    majority_baseline=float(max(yu.mean(), 1 - yu.mean())),
    sensitivity=float(((phat >= 0.5) & (yu == 1)).sum() / n1),
    specificity=float(((phat < 0.5) & (yu == 0)).sum() / n0),
    AUC=float(auc),
)

# ----------------------------------------------------------------------------
# 12. Figure 1
# ----------------------------------------------------------------------------
ages = np.arange(20, 81, 5)
curves = {}
for fval in (0.0, 1.0):
    pts = []
    for a in ages:
        v, g = avg_pred(main, fam=fval, age10=(a - 45) / 10)
        pts.append(inference(v, g, main))
    curves[fval] = pts
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6), gridspec_kw={"width_ratios": [1.6, 1]})
for fval, lab, ls in [(0.0, "No relative abroad", "--"), (1.0, "Relative abroad", "-")]:
    est = np.array([p["est"] for p in curves[fval]])
    lo = np.array([p["lo"] for p in curves[fval]]); hi = np.array([p["hi"] for p in curves[fval]])
    ax[0].plot(ages, est, ls, color="black", label=lab)
    ax[0].fill_between(ages, lo, hi, color="grey", alpha=0.25)
ax[0].set_xlabel("Age"); ax[0].set_ylabel("Pr(willing to leave temporarily)")
ax[0].set_ylim(0, 1); ax[0].legend(frameon=False, fontsize=8)
ax[0].set_title("A. By age and relative abroad", fontsize=9)
xs = np.arange(2); width = 0.35
for i, (flab, col) in enumerate([("No relative abroad", "0.75"), ("Relative abroad", "0.35")]):
    est = [pred_cells[f"{m}|{flab}"]["est"] for m in ("Ethnic Georgian", "Ethnic minority")]
    err = [[e - pred_cells[f"{m}|{flab}"]["lo"] for m, e in zip(("Ethnic Georgian", "Ethnic minority"), est)],
           [pred_cells[f"{m}|{flab}"]["hi"] - e for m, e in zip(("Ethnic Georgian", "Ethnic minority"), est)]]
    ax[1].bar(xs + (i - 0.5) * width, est, width, yerr=err, color=col, capsize=3, label=flab)
ax[1].set_xticks(xs); ax[1].set_xticklabels(["Ethnic Georgian", "Ethnic minority"], fontsize=8)
ax[1].set_ylim(0, 1); ax[1].legend(frameon=False, fontsize=7)
ax[1].set_title("B. By ethnicity (interaction model)", fontsize=9)
fig.tight_layout()
fig.savefig(OUT / "fig1.png", dpi=200)

# ----------------------------------------------------------------------------
# 13. Export
# ----------------------------------------------------------------------------
results = dict(
    design=dict(n_psu=int(n_psu_total), n_strata=int(len(strata_ids)), df=int(DF_DESIGN)),
    sample_flow=flow, outcome_distribution=dist, famclab_distribution=famdist,
    descriptives=desc_rows, willingness_by_group=by_group,
    main_coef=main_coef, main_ame=main_ame, tests=tests,
    probit_ame=probit_ames, lpm_ame=lpm_ames,
    robustness=[dict(spec=s, **a, N=n) for s, a, n in robust],
    remit_ame=remit_ame, english_test=eng_test, heterogeneity=het, predicted_cells=pred_cells,
    diagnostics_unweighted=diag,
    figure_points={("fam=%d" % int(k)): [dict(age=int(a), **p) for a, p in zip(ages, v)]
                   for k, v in curves.items()},
)
(OUT / "results.json").write_text(json.dumps(results, indent=2))


def f(x, d=3):
    return f"{x:.{d}f}"


def star(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


lines = ["# Output tables (generated by code/replicate.py)", "",
         f"Design: {n_psu_total} PSUs, {len(strata_ids)} strata, design df = {DF_DESIGN}", "",
         "## Sample flow"] + [f"- {a}: {b}" for a, b in flow]
lines += ["", "## Table 1A. Descriptive statistics (analysis sample)",
          "| Variable | Weighted mean | Linearized SE | Unweighted mean | Min | Max | N |", "|---|---|---|---|---|---|---|"]
for r in desc_rows:
    lines.append(f"| {r['var']} | {f(r['wmean'])} | {f(r['se'])} | {f(r['umean'])} | {r['min']:g} | {r['max']:g} | {r['n']} |")
lines += ["", "## Table 1B. Willingness to leave temporarily by group (weighted share)",
          "| Group | Share | SE | N |", "|---|---|---|---|"]
for r in by_group:
    lines.append(f"| {r['group']} | {f(r['share'])} | {f(r['se'])} | {r['n']} |")
lines += ["", "## Table 2. Main survey logit", "| Variable | Coef. | SE | AME | AME SE | 95% CI |", "|---|---|---|---|---|---|"]
for n in main["names"]:
    c = main_coef[n]
    key = "age10" if n == "age10" else n
    a = main_ame.get(key) if n not in ("age10^2", "_cons") else None
    ame_txt = f"{f(a['est'])}{star(a['p'])} | {f(a['se'])} | [{f(a['lo'])}, {f(a['hi'])}]" if a else " | | "
    lines.append(f"| {LABELS[n]} | {f(c['b'])}{star(c['p'])} | {f(c['se'])} | {ame_txt} |")
lines += ["", "Wald tests (design-adjusted F):"] + [f"- {k}: F({v['df1']},{v['df2']}) = {f(v['F'],2)}, p = {f(v['p'])}" for k, v in tests.items()]
lines += ["", "## Table 3. AME of relative abroad across specifications", "| Specification | AME | SE | 95% CI | N |", "|---|---|---|---|---|"]
for s, a, n in robust:
    lines.append(f"| {s} | {f(a['est'])}{star(a['p'])} | {f(a['se'])} | [{f(a['lo'])}, {f(a['hi'])}] | {n} |")
lines += ["", f"Remittance receipt AME: {f(remit_ame['est'])} (SE {f(remit_ame['se'])}, p = {f(remit_ame['p'])})",
          f"English block: F({eng_test['df1']},{eng_test['df2']}) = {f(eng_test['F'],2)}, p = {f(eng_test['p'])}",
          "", "## Heterogeneity (exploratory)"]
for k in ("majority", "minority", "difference"):
    a = het[k]; lines.append(f"- AME of fam, {k}: {f(a['est'])} (SE {f(a['se'])}, p = {f(a['p'])}, CI [{f(a['lo'])}, {f(a['hi'])}])")
lines.append(f"- interaction coef: {f(inter_coef['b'])} (SE {f(inter_coef['se'])}, p = {f(inter_coef['p'])})")
lines.append(f"- cells: {het['cells']}")
lines += ["", "## Unweighted diagnostics"] + [f"- {k}: {v}" for k, v in diag.items()]
(OUT / "tables.md").write_text("\n".join(lines), encoding="utf-8")
print("\n".join(lines))

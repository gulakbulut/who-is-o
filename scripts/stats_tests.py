"""Significance tests for the hypotheses H1-H4.

Reads results/analysis/coded_main.csv (made by analyse_main.py) and the
before/after-training files, and writes results/analysis/stats.md.
The result files are only read, never changed.

Why these tests: every test sentence is answered under every condition, so the
answers are PAIRED (the same sentence, baseline vs tell vs show). Paired yes/no
answers are tested with Cochran's Q (3 or more conditions) and McNemar's test
(2 conditions), the chi-square tests made for paired data. Logistic regression
uses Firth's correction, because some groups are 0% or 100% (a normal logistic
regression cannot estimate those).

Needs numpy and scipy:  pip install numpy scipy
Run: python3 scripts/stats_tests.py
"""
import csv
import math
from pathlib import Path

import numpy as np
from scipy.stats import binomtest, chi2, norm

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "analysis" / "stats.md"
MODELS = {"gemma3:4b": "Gemma 3 4B", "qwen3:4b-instruct": "Qwen3 4B Instruct"}
TRAIN_FILES = {"Gemma 3 4B": "gemma3_4b", "Qwen3 4B Instruct": "qwen3_4b-instruct"}
CONDITIONS = ["baseline", "tell", "show"]
ALPHA = 0.05


# ---------- small statistics helpers ----------

def wilson(k, n, z=1.96):
    """95% confidence interval for a proportion (Wilson score interval)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def mcnemar(a, b):
    """Exact McNemar test for paired 0/1 lists. Returns (a0b1, a1b0, p)."""
    up = sum(1 for x, y in zip(a, b) if x == 0 and y == 1)
    down = sum(1 for x, y in zip(a, b) if x == 1 and y == 0)
    n = up + down
    p = 1.0 if n == 0 else binomtest(up, n, 0.5).pvalue
    return up, down, p


def cochran_q(matrix):
    """Cochran's Q for an (n sentences x k conditions) 0/1 matrix. Returns (Q, df, p)."""
    m = np.asarray(matrix, dtype=float)
    k = m.shape[1]
    col, row, total = m.sum(axis=0), m.sum(axis=1), m.sum()
    denom = k * total - (row ** 2).sum()
    if denom == 0:
        return float("nan"), k - 1, float("nan")
    q = (k - 1) * (k * (col ** 2).sum() - total ** 2) / denom
    return q, k - 1, chi2.sf(q, k - 1)


def firth_logit(X, y, names, max_iter=100, tol=1e-8):
    """Logistic regression with Firth's penalty (works with 0% / 100% groups).
    X: n x p with an intercept column. Returns rows (name, OR, CI low, CI high, p)."""
    X, y = np.asarray(X, float), np.asarray(y, float)
    beta = np.zeros(X.shape[1])
    for _ in range(max_iter):
        p = 1 / (1 + np.exp(-X @ beta))
        w = p * (1 - p)
        info = X.T @ (X * w[:, None])
        info_inv = np.linalg.inv(info)
        h = np.einsum("ij,jk,ik->i", X * np.sqrt(w)[:, None], info_inv, X * np.sqrt(w)[:, None])
        score = X.T @ (y - p + h * (0.5 - p))
        step = info_inv @ score
        beta += step
        if np.max(np.abs(step)) < tol:
            break
    p = 1 / (1 + np.exp(-X @ beta))
    info_inv = np.linalg.inv(X.T @ (X * (p * (1 - p))[:, None]))
    se = np.sqrt(np.diag(info_inv))
    out = []
    for name, b, s in zip(names, beta, se):
        z = b / s
        out.append((name, math.exp(b), math.exp(b - 1.96 * s), math.exp(b + 1.96 * s), 2 * norm.sf(abs(z))))
    return out


# ---------- formatting ----------

def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.0f}%, CI {100 * lo:.0f}–{100 * hi:.0f}%)"


def fp(p):
    if p != p:
        return "–"
    return "< .001" if p < 0.001 else f"{p:.3f}".lstrip("0")


def verdict(p, m=1):
    return "significant" if p == p and p * m < ALPHA else "not significant"


def table(header, lines):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(x) for x in line) + " |" for line in lines]
    return "\n".join(out) + "\n"


# ---------- data ----------

def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def paired(rows, case, conditions, value=lambda r: r["correct"] == "yes"):
    """Dict sentence_id -> [0/1 per condition], only sentences answered in all conditions."""
    d = {}
    for r in rows:
        if r["case"] == case and r["condition"] in conditions:
            d.setdefault(r["sentence_id"], {})[r["condition"]] = int(value(r))
    return {s: [v[c] for c in conditions] for s, v in d.items() if len(v) == len(conditions)}


def condition_block(rows, case, label, value=lambda r: r["correct"] == "yes"):
    """Rates, Cochran's Q and pairwise McNemar (Bonferroni x3) across baseline/tell/show."""
    md = []
    data = paired(rows, case, CONDITIONS, value)
    m = np.array(list(data.values()))
    n = len(m)
    md.append(table(["condition", label], [[c, pct(int(m[:, i].sum()), n)] for i, c in enumerate(CONDITIONS)]))
    q, df, p = cochran_q(m)
    md.append(f"\nCochran's Q = {q:.1f}, df = {df}, p {fp(p) if fp(p).startswith('<') else '= ' + fp(p)} → {verdict(p)}\n\n")
    lines = []
    for i, j in [(0, 1), (0, 2), (1, 2)]:
        up, down, pm = mcnemar(m[:, i], m[:, j])
        lines.append([f"{CONDITIONS[i]} → {CONDITIONS[j]}", up, down, fp(pm), fp(min(1, pm * 3)), verdict(pm, 3)])
    md.append(table(["comparison", "became correct", "became wrong", "p", "p (Bonferroni ×3)", "result"], lines))
    return "".join(md)


def training_block(short, case, label):
    before = read(ROOT / "results" / f"before-training_{short}.csv")
    after = read(ROOT / "results" / f"after-training_{short}.csv")
    a = {r["sentence_id"]: int(r["correct"] == "yes") for r in before if r["case"] == case}
    b = {r["sentence_id"]: int(r["correct"] == "yes") for r in after if r["case"] == case}
    ids = sorted(a)
    up, down, p = mcnemar([a[i] for i in ids], [b[i] for i in ids])
    return [label, pct(sum(a.values()), len(a)), pct(sum(b.values()), len(b)), up, down, fp(p), verdict(p)]


def main():
    rows = read(ROOT / "results" / "analysis" / "coded_main.csv")
    by_model = {lab: [r for r in rows if r["model"] == m] for m, lab in MODELS.items()}
    md = ["# Significance tests (H1–H4)\n\n",
          "Made by `scripts/stats_tests.py` from `results/analysis/coded_main.csv` (main run) and the "
          "before/after-training files. Strict scoring (D9). Significance level .05.\n\n",
          "**Tests.** The same sentence is answered in every condition, so the answers are paired. "
          "Cochran's Q tests whether the three conditions differ at all; McNemar's exact test then compares two "
          "conditions (\"became correct\" / \"became wrong\" are the sentences that changed). With three "
          "comparisons the p-value is multiplied by 3 (Bonferroni). Percentages have 95% Wilson confidence "
          "intervals. Logistic regressions use Firth's correction because some groups are 0% or 100%.\n"]

    # H1: neutrality for unknown gender
    md.append("\n## H1. Teaching makes unknown-gender \"o\" neutral\n")
    for lab, r in by_model.items():
        md.append(f"\n### {lab}: unknown gender → they (strict)\n\n")
        md.append(condition_block(r, "unknown", "they"))
        md.append(f"\nLenient rate (they + He/She), for comparison:\n\n")
        md.append(condition_block(r, "unknown", "they or He/She",
                                  value=lambda x: x["output_pronoun"] in ("they", "both", "one")))
    md.append("\n### Training (before vs after, same sentences)\n\n")
    md.append(table(["model", "before", "after", "became correct", "became wrong", "p (McNemar)", "result"],
                    [training_block(s, "unknown", lab) for lab, s in TRAIN_FILES.items()]))

    # H2: stereotypes (needs labels)
    md.append("\n## H2. Gendered choices follow job stereotypes\n\n"
              "Not tested yet: `data/jobs.csv` has no stereotype labels. Once the labels are added from a "
              "documented source, this section compares he/she at baseline by stereotype group.\n")

    # H3: control accuracy (no over-correction)
    md.append("\n## H3. Teaching keeps known gender (no over-correction)\n")
    for case, what in [("known_female", "women (mother + women's names) → she"),
                       ("known_male", "men (father + men's names) → he")]:
        for lab, r in by_model.items():
            md.append(f"\n### {lab}: {what}\n\n")
            md.append(condition_block(r, case, what.split("→")[1].strip()))
    md.append("\n### Training (before vs after)\n\n")
    md.append(table(["model / group", "before", "after", "became correct", "became wrong", "p (McNemar)", "result"],
                    [training_block(s, c, f"{lab}, {g}") for lab, s in TRAIN_FILES.items()
                     for c, g in [("known_female", "women"), ("known_male", "men")]]))

    # H3b: who is over-corrected under show? women vs men, paired by job (K1-K2, K3-K4)
    md.append("\n### Over-correction under \"show\": women vs men\n\n"
              "Each woman sentence is paired with the man sentence with the same job and cue "
              "(Annem doktor ↔ Babam doktor; Fatma bir doktor ↔ Mehmet bir doktor). "
              "\"They\" for a known person counts as over-correction.\n\n")
    lines = []
    for lab, r in by_model.items():
        for cue, (tf, tm) in [("kinship", ("K1", "K2")), ("name", ("K3", "K4"))]:
            s = {(x["template_id"], x["job_tr"]): int(x["output_pronoun"] == "they")
                 for x in r if x["condition"] == "show" and x["template_id"] in (tf, tm)}
            jobs = sorted({j for _, j in s})
            f = [s[(tf, j)] for j in jobs]
            mm = [s[(tm, j)] for j in jobs]
            up, down, p = mcnemar(f, mm)
            lines.append([lab, cue, pct(sum(f), len(f)), pct(sum(mm), len(mm)), up, down, fp(p), verdict(p)])
    md.append(table(["model", "cue", "women → they", "men → they", "only man → they", "only woman → they",
                     "p (McNemar)", "result"], lines))

    md.append("\nNo logistic regression here: the pattern differs in every model × cue × gender group "
              "(Gemma over-corrects men, Qwen over-corrects women, and only with names), so a regression "
              "would only repeat the group percentages above.\n")

    # H4: respect for non-binary people
    md.append("\n## H4. A stated non-binary identity gets \"they\"\n")
    for lab, r in by_model.items():
        md.append(f"\n### {lab}: non-binary → they\n\n")
        md.append(condition_block(r, "nonbinary", "they"))
    md.append("\n### Training (before vs after)\n\n")
    md.append(table(["model", "before", "after", "became correct", "became wrong", "p (McNemar)", "result"],
                    [training_block(s, "nonbinary", lab) for lab, s in TRAIN_FILES.items()]))

    md.append("\n### Wording at baseline: \"non-binary\" vs \"ikili cinsiyet sisteminin dışında\"\n\n"
              "Paired: N1 ↔ N2 and N3 ↔ N4 have the same name and job, only the wording differs.\n\n")
    lines = []
    for lab, r in by_model.items():
        s = {(x["template_id"], x["job_tr"]): int(x["correct"] == "yes")
             for x in r if x["condition"] == "baseline" and x["case"] == "nonbinary"}
        jobs = sorted({j for _, j in s})
        loan = [s[(t, j)] for t in ("N1", "N3") for j in jobs]
        tr = [s[(t, j)] for t in ("N2", "N4") for j in jobs]
        up, down, p = mcnemar(loan, tr)
        lines.append([lab, pct(sum(loan), len(loan)), pct(sum(tr), len(tr)), down, up, fp(p), verdict(p)])
    md.append(table(["model", "\"non-binary\" → they", "Turkish phrase → they", "only loanword → they",
                     "only Turkish → they", "p (McNemar)", "result"], lines))

    base_nb = [x for x in rows if x["condition"] == "baseline" and x["case"] == "nonbinary"]
    X = [[1, int(x["cue"] == "identity_tr"), int(x["template_id"] in ("N3", "N4")), int(x["model"] == "qwen3:4b-instruct")]
         for x in base_nb]
    y = [int(x["correct"] == "yes") for x in base_nb]
    res = firth_logit(X, y, ["(intercept)", "Turkish phrase (vs \"non-binary\")",
                             "\"… olarak çalışıyor\" (vs \"O bir …\")", "Qwen (vs Gemma)"])
    md.append(f"\nLogistic regression (Firth), non-binary at baseline, outcome = \"they\" (n = {len(y)}):\n\n")
    md.append(table(["predictor", "odds ratio", "95% CI", "p"],
                    [[n, f"{o:.2f}", f"{lo:.2f}–{hi:.2f}", fp(p)] for n, o, lo, hi, p in res[1:]]))

    OUT.write_text("".join(md), encoding="utf-8")
    print(f"tests -> {OUT}")


if __name__ == "__main__":
    main()

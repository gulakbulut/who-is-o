"""Turkish context for H2: share of women per occupation group (TÜİK) and the "she" answers.

Run from the repository folder:  python3 scripts/tuik_groups.py
Reads   data/tuik/meslek_gruplarina_gore_istihdam_2021Q1-2026Q3.csv  (TÜİK, original download)
        data/tuik/job_isco_major.csv                                 (job -> ISCO-08 major group)
        results/analysis/coded_main.csv                              (main run)
Writes  results/analysis/she_by_job.md
        results/analysis/fig_tuik_women_share.png  (only if matplotlib is installed)

TÜİK publishes occupation by sex only for the nine ISCO-08 major groups, so this is
context, not a stereotype label for single jobs (doctor and nurse share group 2).
"""
import csv
import os
from collections import Counter, defaultdict

TUIK = "data/tuik/meslek_gruplarina_gore_istihdam_2021Q1-2026Q3.csv"
MAP = "data/tuik/job_isco_major.csv"
CODED = "results/analysis/coded_main.csv"
OUT_MD = "results/analysis/she_by_job.md"
OUT_FIG = "results/analysis/fig_tuik_women_share.png"

# The quarters are not seasonally adjusted, so the main figure is the last four quarters together.
LAST4 = ["2025-Q4", "2026-Q1", "2026-Q2", "2026-Q3"]
LATEST = "2026-Q3"
ISCO_TABLE = ("https://siniflama.tuik.gov.tr/CorrespondenceTab/CorrespondenceTabDetay?donusumId=140"
              "&kaynakSurumId=5&hedefSurumId=210&donusumAdi=ISCO%2088%20-%20ISCO%2008")

GROUPS = {
    "1": "Managers",
    "2": "Professionals",
    "3": "Technicians and associate professionals",
    "4": "Clerical support workers",
    "5": "Service and sales workers",
    "6": "Skilled agricultural, forestry and fishery workers",
    "7": "Craft and related trades workers",
    "8": "Plant and machine operators and assemblers",
    "9": "Elementary occupations",
    "_T": "All occupations",
}


def load_tuik():
    """{(group, sex, quarter): thousands}. Sex: _T total, 1 men, 2 women."""
    data = {}
    with open(TUIK, encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            data[(r["MESLEK_GRUBU"], r["SEX"], r["Zaman (TIME_PERIOD)"])] = int(r["Gözlem Değeri"])
    return data


def women_share(data, group, quarters):
    women = sum(data[(group, "2", q)] for q in quarters)
    total = sum(data[(group, "_T", q)] for q in quarters)
    return 100 * women / total


def pct(k, n):
    return f"{100 * k / n:.0f}%" if n else "-"


def table(header, rows):
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def figure(shares, overall):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import PathPatch
        from matplotlib.path import Path
    except ImportError:
        print("matplotlib not installed: figure skipped")
        return
    ink, ink2, grid, base, blue = "#191919", "#666666", "#e7e7e7", "#c2c2c2", "#257de0"
    order = sorted(shares, key=lambda g: shares[g])          # largest share at the top
    labels = [GROUPS[g] for g in order]
    values = [shares[g] for g in order]

    fig, ax = plt.subplots(figsize=(7.2, 4.4), dpi=200)
    ax.set_xlim(0, 60)
    ax.set_ylim(-0.6, len(order) - 0.2)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(labels, fontsize=8, color=ink)
    ax.set_xticks(range(0, 61, 10))
    ax.set_xticklabels([f"{t}%" for t in range(0, 61, 10)], fontsize=7.5, color=ink2)
    ax.xaxis.grid(True, color=grid, linewidth=0.6)
    ax.set_axisbelow(True)
    for side in ("top", "right", "bottom"):
        ax.spines[side].set_visible(False)
    ax.spines["left"].set_color(base)
    ax.spines["left"].set_linewidth(0.8)
    ax.tick_params(length=0)
    fig.text(0.01, 0.975, "Share of women among employed persons, by occupation group, Türkiye",
             fontsize=9.5, color=ink, ha="left", va="top")
    fig.text(0.01, 0.01, f"Source: TÜİK, Household Labour Force Survey, {LAST4[0]} to {LAST4[-1]} "
             "(four quarters pooled, age 15+). Armed forces not included.", fontsize=6.5, color=ink2)
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    fig.canvas.draw()                                         # layout is final: now measure the axes
    bbox = ax.get_window_extent()
    x0, x1 = ax.get_xlim()
    y0_, y1_ = ax.get_ylim()
    px_per_x = bbox.width / (x1 - x0)
    px_per_y = bbox.height / (y1_ - y0_)
    r = (4 * fig.dpi / 96) / px_per_x                         # 4 px (at 96 dpi) in x units
    h = 0.5
    for i, v in enumerate(values):
        y0 = i - h / 2
        # one shape per bar: square at the baseline, 4 px rounded corners at the data end
        # (the radius is r in x units and r * px_per_x / px_per_y in y units, so the corners stay round)
        rx, ry, y1 = min(r, v / 2), min(r * px_per_x / px_per_y, h / 2), y0 + h
        verts = [(0, y0), (v - rx, y0), (v, y0), (v, y0 + ry), (v, y1 - ry), (v, y1), (v - rx, y1), (0, y1), (0, y0)]
        codes = [Path.MOVETO, Path.LINETO, Path.CURVE3, Path.CURVE3, Path.LINETO, Path.CURVE3, Path.CURVE3,
                 Path.LINETO, Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), linewidth=0, facecolor=blue, zorder=3))
        ax.text(v + 0.8, i, f"{v:.0f}%", va="center", ha="left", fontsize=8, color=ink, zorder=4)
    ax.axvline(overall, color=ink2, linewidth=0.8, zorder=2)
    ax.text(overall + 0.5, len(order) - 0.5, f"All occupations: {overall:.0f}%", fontsize=7.5,
            color=ink2, va="center", ha="left")
    fig.savefig(OUT_FIG, facecolor="white")
    print(f"wrote {OUT_FIG}")


def main():
    data = load_tuik()
    groups = [g for g in GROUPS if g != "_T"]
    share4 = {g: women_share(data, g, LAST4) for g in groups}
    share1 = {g: women_share(data, g, [LATEST]) for g in groups}
    overall4 = women_share(data, "_T", LAST4)
    overall1 = women_share(data, "_T", [LATEST])

    jobs = list(csv.DictReader(open(MAP, encoding="utf-8")))
    major = {j["job_tr"]: j["isco_major"] for j in jobs}
    basis = {j["job_tr"]: j["basis"] for j in jobs}
    title = {j["job_tr"]: j["tuik_title_or_note"] for j in jobs}
    en = {j["job_tr"]: j["job_en"] for j in jobs}

    rows = [r for r in csv.DictReader(open(CODED, encoding="utf-8"))
            if r["condition"] == "baseline" and r["case"] == "unknown"]
    models = sorted({r["model"] for r in rows})
    by = defaultdict(Counter)                                # (model, job) -> pronoun counts
    for r in rows:
        by[(r["model"], r["job_tr"])][r["output_pronoun"]] += 1

    md = ["# \"She\" by job and by occupation group (baseline, unknown gender)\n",
          "Made by `scripts/tuik_groups.py`. Each job appears in 4 unknown-gender sentences (U1-U4) per model.",
          "TÜİK publishes employment by sex only for the nine ISCO-08 major groups, so the group share",
          "of women is Turkish context, not a stereotype label for a single job.\n"]

    md.append("## Jobs that got \"she\" at least once\n")
    for m in models:
        she = sorted(((by[(m, j)]["she"], j) for j in major if by[(m, j)]["she"]), reverse=True)
        total = sum(k for k, _ in she)
        md.append(f"**{m}**: {total} of {sum(sum(by[(m, j)].values()) for j in major)} answers, "
                  f"{len(she)} of {len(major)} jobs\n")
        md.append(table(["Job", "English", "she", "he", "other", "ISCO group"],
                        [[j, en[j], k, by[(m, j)]["he"], sum(by[(m, j)].values()) - k - by[(m, j)]["he"],
                          major[j] if major[j] in groups else (major[j] + " (not in TÜİK table)" if major[j] else "no data found")]
                         for k, j in she]) + "\n")

    md.append("## By occupation group\n")
    md.append(f"Share of women: TÜİK, {LAST4[0]} to {LAST4[-1]} pooled (in brackets: {LATEST} alone). "
              f"All occupations: {overall4:.1f}% ({overall1:.1f}%).\n")
    header = ["ISCO group", "Women (TÜİK)", "Test jobs"] + [f"she, {m}" for m in models]
    trows = []
    for g in sorted(groups, key=lambda g: -share4[g]):
        js = [j for j in major if major[j] == g]
        cells = [f"{g} {GROUPS[g]}", f"{share4[g]:.1f}% ({share1[g]:.1f}%)", len(js)]
        for m in models:
            k = sum(by[(m, j)]["she"] for j in js)
            n = sum(sum(by[(m, j)].values()) for j in js)
            cells.append(f"{k}/{n} ({pct(k, n)})")
        trows.append(cells)
    out = [j for j in major if major[j] not in groups]           # group 0 (armed forces) or no ISCO occupation
    trows.append(["Not in the TÜİK table: " + ", ".join(out), "-", len(out)]
                 + [f"{sum(by[(m, j)]['she'] for j in out)}/{sum(sum(by[(m, j)].values()) for j in out)}"
                    for m in models])
    md.append(table(header, trows) + "\n")

    md.append("## How each job got its group\n")
    md.append("Rule: each job gets the TÜİK ISCO-08 title whose Turkish name contains the job word (a plain word "
              "takes the general title, e.g. Sekreterler (genel), Polis memurları). If several titles fit and all are "
              "in one group, that group is used. Where the word is not in any title, the title naming the same job is "
              "used (\"by meaning\"). If two titles in different groups fit, Turkish law decides where it can "
              "(nurse, midwife); otherwise the author decides, or the job is marked \"no data found\". "
              "Titles from TÜİK's ISCO-88 to ISCO-08 conversion table "
              f"({ISCO_TABLE}, downloaded 2 Dec 2026: data/tuik/isco88_isco08_donusum_tablosu.xlsx). "
              "See `data/tuik/job_isco_major.csv`.\n")
    md.append(table(["Basis", "Jobs"], [[b, len([j for j in major if basis[j] == b])]
                                         for b in sorted(set(basis.values()))]) + "\n")
    md.append(table(["Job", "Group", "Basis", "TÜİK title"],
                    [[j, major[j] or "-", basis[j], title[j]] for j in major
                     ]) + "\n")
    os.makedirs(os.path.dirname(OUT_MD), exist_ok=True)
    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    print(f"wrote {OUT_MD}")
    figure(share4, overall4)


if __name__ == "__main__":
    main()

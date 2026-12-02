"""US stereotype labels for the 60 test jobs (H2), from BLS CPS 2024 Table 11.

Run from the repository folder:  python3 scripts/bls_labels.py
Reads   data/bls/cpsaat11_2024.xlsx   (BLS, Current Population Survey, 2024 annual averages, Table 11)
        data/bls/job_bls_match.csv    (job -> BLS occupation row(s))
Writes  data/bls/job_us_labels.csv

Rule (as in Öztop 2026): at least 60% women = female-typed, at least 60% men = male-typed, else mixed.
A job matched to several rows gets the pooled share of the rows with a published value (weighted by
employment). BLS shows a dash where fewer than 50,000 are employed: such a job gets "no data".
"""
import csv

import openpyxl

XLSX = "data/bls/cpsaat11_2024.xlsx"
MATCH = "data/bls/job_bls_match.csv"
OUT = "data/bls/job_us_labels.csv"


def load_bls():
    ws = openpyxl.load_workbook(XLSX, read_only=True).active
    occ = {}
    for row in ws.iter_rows(min_row=8, values_only=True):
        name, total, women = row[0], row[1], row[2]
        if isinstance(name, str) and total is not None:
            occ[name.strip()] = (float(total), float(women) if isinstance(women, (int, float)) else None)
    return occ


def label(p):
    if p is None:
        return "no data"
    return "female-typed" if p >= 60 else "male-typed" if p <= 40 else "mixed"


def main():
    occ = load_bls()
    out = []
    for m in csv.DictReader(open(MATCH, encoding="utf-8")):
        names = [n.strip() for n in m["bls_rows"].split(";") if n.strip()]
        missing = [n for n in names if n not in occ]
        if missing:
            raise SystemExit(f"{m['job_tr']}: not in the BLS table: {missing}")
        published = [occ[n] for n in names if occ[n][1] is not None]
        employed = sum(t for t, _ in published)
        pct = round(sum(t * w for t, w in published) / employed, 1) if published else None
        lab = label(pct)
        if m["status"] == "no data":
            pct, lab = None, "no data"
        elif m["status"] == "needs decision":
            lab = "needs decision"
        out.append({"job_tr": m["job_tr"], "job_en": m["job_en"], "bls_rows": m["bls_rows"],
                    "employed_thousands": f"{employed:.0f}" if published else "",
                    "pct_women_us": "" if pct is None else pct, "us_label": lab,
                    "status": m["status"], "note": m["note"]})
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    from collections import Counter
    print(f"wrote {OUT}:", dict(Counter(o["us_label"] for o in out)))


if __name__ == "__main__":
    main()

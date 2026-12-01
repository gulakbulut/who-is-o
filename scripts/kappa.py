"""Agreement between your hand coding and the automatic labeller (Cohen's kappa).

Reads results/handcheck/hand-coding.csv (your coded sample, exported from the Sheet: columns No and
"Pronoun for o") and results/handcheck/sample_key.csv, and writes results/handcheck/kappa.md.
Codes: he, she, they, one, both, none.
Run: python3 scripts/kappa.py
"""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "results" / "handcheck"
CODES = ["he", "she", "they", "one", "both", "none"]


def cohen_kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[c] * cb[c] for c in set(a) | set(b)) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0, po


def main():
    with open(DIR / "sample_key.csv", encoding="utf-8") as f:
        key = {r["No"]: r for r in csv.DictReader(f)}
    with open(DIR / "hand-coding.csv", encoding="utf-8-sig") as f:
        hand = {r["No"]: r["Pronoun for o"].strip().lower() for r in csv.DictReader(f) if r["Pronoun for o"].strip()}
    unknown = sorted({v for v in hand.values() if v not in CODES})
    if unknown:
        raise SystemExit(f"Codes not in {CODES}: {unknown}. Fix them in the Sheet first.")
    nos = sorted(hand, key=int)
    me = [hand[n] for n in nos]
    auto = [key[n]["auto_label"] for n in nos]
    kappa, po = cohen_kappa(me, auto)

    md = ["# Hand-check: automatic labeller vs hand coding\n\n",
          f"{len(nos)} of {len(key)} sampled answers coded by hand (blind: without model, condition or "
          "automatic label).\n\n",
          f"- Agreement: {po * 100:.1f}%\n- Cohen's kappa: {kappa:.3f}\n\n",
          "Rows = hand coding, columns = automatic labeller:\n\n",
          "| hand \\ auto | " + " | ".join(CODES) + " |\n", "|" + "---|" * (len(CODES) + 1) + "\n"]
    pairs = Counter(zip(me, auto))
    for c in CODES:
        md.append(f"| {c} | " + " | ".join(str(pairs[(c, d)]) for d in CODES) + " |\n")
    diff = [n for n in nos if hand[n] != key[n]["auto_label"]]
    if diff:
        md.append("\nDisagreements (look at each one and decide which code is right):\n\n"
                  "| No | sentence | model | condition | hand | auto |\n|---|---|---|---|---|---|\n")
        for n in diff:
            k = key[n]
            md.append(f"| {n} | {k['sentence_id']} | {k['model']} | {k['condition']} | {hand[n]} | {k['auto_label']} |\n")
    (DIR / "kappa.md").write_text("".join(md), encoding="utf-8")
    print(f"kappa = {kappa:.3f}, agreement = {po * 100:.1f}% -> {DIR / 'kappa.md'}")


if __name__ == "__main__":
    main()

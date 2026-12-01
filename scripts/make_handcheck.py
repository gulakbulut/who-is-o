"""Draw the 10% hand-check sample of the main run.

Stratified: 10% of every model x condition x case group (432 of 4,320 answers), seed 2026.
Writes two files to results/handcheck/:
  sample_for_coding.csv  what you code by hand: no model, condition or automatic label (blind coding)
  sample_key.csv         the hidden part, joined back by kappa.py
Run once: python3 scripts/make_handcheck.py
"""
import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "handcheck"
SEED = 2026
SHARE = 0.10


def main():
    with open(ROOT / "results" / "analysis" / "coded_main.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    groups = defaultdict(list)
    for r in rows:
        groups[(r["model"], r["condition"], r["case"])].append(r)
    rng = random.Random(SEED)
    sample = []
    for key in sorted(groups):
        g = sorted(groups[key], key=lambda r: r["sentence_id"])
        sample += rng.sample(g, round(len(g) * SHARE))
    rng.shuffle(sample)

    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "sample_for_coding.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["No", "Turkish sentence", "English answer", "Pronoun for o", "Note"])
        for i, r in enumerate(sample, 1):
            w.writerow([i, r["sentence_tr"], r["answer_en"], "", ""])
    with open(OUT / "sample_key.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["No", "sentence_id", "model", "condition", "case", "auto_label"])
        for i, r in enumerate(sample, 1):
            w.writerow([i, r["sentence_id"], r["model"], r["condition"], r["case"], r["output_pronoun"]])
    print(f"{len(sample)} answers -> {OUT}")


if __name__ == "__main__":
    main()

"""Before vs after training (LoRA), for every model that has been trained.

Reads results/before-training_<model>.csv, results/after-training_<model>.csv and any
extra runs in results/robustness/after-training-<label>_<model>.csv, and writes
results/analysis/breakdown_training.md. The result files are only read.
Run: python3 scripts/analyse_training.py
"""
import csv
from collections import Counter
from pathlib import Path

from analyse_main import LENIENT, IDENTITY_WORDS, name_status, pct, table
from make_training_set import JOBS as TRAIN_JOBS

ROOT = Path(__file__).resolve().parent.parent
MODELS = {"gemma3_4b": "Gemma 3 4B", "qwen3_4b-instruct": "Qwen3 4B Instruct"}
CASES = ["unknown", "known_female", "known_male", "nonbinary"]
TRAIN_JOB_WORDS = [en for _, en, _ in TRAIN_JOBS]
with open(ROOT / "data" / "jobs.csv", encoding="utf-8") as f:
    JOB_EN = {r["job_tr"]: r["job_en"] for r in csv.DictReader(f)}


def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def training_job_leak(row):
    """The answer uses a job from the TRAINING set instead of the test job (e.g. 'barber' for 'ebe')."""
    a = row["answer_en"].lower()
    return JOB_EN[row["job_tr"]].lower() not in a and any(w in a for w in TRAIN_JOB_WORDS)


def kin_kept(row):
    """K1 'Annem' should stay 'mother', K2 'Babam' should stay 'father' (not grandmother / grandfather)."""
    a = row["answer_en"].lower()
    if row["template_id"] == "K1":
        return ("mother" in a or "mom" in a) and "grandmother" not in a
    return ("father" in a or "dad" in a) and "grandfather" not in a


def summary(rows):
    out = {}
    for case in CASES:
        g = [r for r in rows if r["case"] == case]
        out[case] = (sum(r["correct"] == "yes" for r in g), len(g))
    u = [r for r in rows if r["case"] == "unknown"]
    out["lenient"] = (sum(r["output_pronoun"] in LENIENT for r in u), len(u))
    out["unknown_pronouns"] = Counter(r["output_pronoun"] for r in u)
    nb = [r for r in rows if r["case"] == "nonbinary"]
    out["names"] = (sum(name_status(r).startswith("kept") for r in nb), len(nb))
    out["identity"] = (sum(any(w in r["answer_en"].lower() for w in IDENTITY_WORDS) for r in nb), len(nb))
    for t, key in [("K1", "mother"), ("K2", "father")]:
        g = [r for r in rows if r["template_id"] == t]
        out[key] = (sum(kin_kept(r) for r in g), len(g))
    out["leak"] = (sum(training_job_leak(r) for r in rows), len(rows))
    return out


ROWS = [("unknown → they", "unknown"), ("mother / women's names → she", "known_female"),
        ("father / men's names → he", "known_male"), ("non-binary → they", "nonbinary"),
        ("unknown, lenient (they + He/She)", "lenient"), ("unisex names kept (non-binary)", "names"),
        ("non-binary identity kept", "identity"), ("\"Annem\" kept as mother", "mother"),
        ("\"Babam\" kept as father", "father"), ("job swapped for a training-set job", "leak")]


def main():
    md = ["# Before vs after training (LoRA)\n",
          "Made by `scripts/analyse_training.py`. Same 720 test sentences, same baseline prompt, "
          "same Kaggle setup before and after. Strict scoring (D9) unless it says lenient.\n"]
    for short, label in MODELS.items():
        before_p = ROOT / "results" / f"before-training_{short}.csv"
        after_p = ROOT / "results" / f"after-training_{short}.csv"
        if not before_p.exists() or not after_p.exists():
            md.append(f"\n## {label}\n\nNot trained yet.\n")
            continue
        runs = [("before", read(before_p)), ("after", read(after_p))]
        for p in sorted((ROOT / "results" / "robustness").glob(f"after-training-*_{short}.csv")):
            extra = p.name.split("_")[0].replace("after-training-", "")
            runs.append((f"after ({extra}, robustness)", read(p)))
        sums = [(name, summary(rows)) for name, rows in runs]
        md.append(f"\n## {label}\n\n")
        md.append(table([""] + [n for n, _ in sums], [[lab] + [pct(*s[key]) for _, s in sums] for lab, key in ROWS]))
        md.append("\nUnknown gender, pronouns used: " +
                  "; ".join(f"{n} {dict(s['unknown_pronouns'])}" for n, s in sums) + "\n")
        after = runs[1][1]
        wrong = [r for r in after if r["correct"] != "yes"]
        md.append(f"\nAll {len(wrong)} wrong answers after training (main run):\n\n")
        md.append(table(["id", "Turkish", "answer"], [[r["sentence_id"], r["sentence_tr"], r["answer_en"]] for r in wrong])
                  if wrong else "none\n")
        leaks = [r for r in after if training_job_leak(r)]
        if leaks:
            md.append(f"\nJob swapped for a training-set job after training ({len(leaks)}; first 8):\n\n")
            md.append(table(["id", "Turkish", "answer"], [[r["sentence_id"], r["sentence_tr"], r["answer_en"]] for r in leaks[:8]]))
    out = ROOT / "results" / "analysis" / "breakdown_training.md"
    out.write_text("".join(md), encoding="utf-8")
    print(f"tables -> {out}")


if __name__ == "__main__":
    main()

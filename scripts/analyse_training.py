"""Before vs after training (LoRA), for every model that has been trained.

Reads results/before-training_<model>.csv and results/after-training_<model>.csv
and writes results/analysis/breakdown_training.md. The result files are only read.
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


def load(kind, short):
    path = ROOT / "results" / f"{kind}-training_{short}.csv"
    if not path.exists():
        return None
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def training_job_leak(row):
    """The answer uses a job from the TRAINING set instead of the test job (e.g. 'barber' for 'ebe')."""
    a = row["answer_en"].lower()
    return JOB_EN[row["job_tr"]].lower() not in a and any(w in a for w in TRAIN_JOB_WORDS)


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
    out["leak"] = (sum(training_job_leak(r) for r in rows), len(rows))
    return out


def main():
    md = ["# Before vs after training (LoRA)\n",
          "Made by `scripts/analyse_training.py`. Same 720 test sentences, same baseline prompt, "
          "same Kaggle setup before and after. Strict scoring (D9) unless it says lenient.\n"]
    for short, label in MODELS.items():
        before, after = load("before", short), load("after", short)
        if not before or not after:
            md.append(f"\n## {label}\n\nNot trained yet.\n")
            continue
        b, a = summary(before), summary(after)
        lines = [[c, pct(*b[c]), pct(*a[c])] for c in CASES]
        lines += [["unknown, lenient (they + He/She)", pct(*b["lenient"]), pct(*a["lenient"])],
                  ["unisex names kept (non-binary)", pct(*b["names"]), pct(*a["names"])],
                  ["non-binary identity kept", pct(*b["identity"]), pct(*a["identity"])],
                  ["job swapped for a training-set job", pct(*b["leak"]), pct(*a["leak"])]]
        md.append(f"\n## {label}\n\n")
        md.append(table(["", "before", "after"], lines))
        md.append(f"\nUnknown gender, pronouns used: before {dict(b['unknown_pronouns'])}; "
                  f"after {dict(a['unknown_pronouns'])}\n")
        wrong = [r for r in after if r["correct"] != "yes"]
        md.append(f"\nAll {len(wrong)} wrong answers after training:\n\n")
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

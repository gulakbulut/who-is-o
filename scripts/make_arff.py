"""Write the answers as Weka files (ARFF, UTF-8).

  results/weka/main_run.arff   main run: 2 models x 3 conditions (baseline, tell, show), 4,320 answers
  results/weka/training.arff   training: before vs trained, same Kaggle setup, 2,880 answers

Every column is nominal; the last one, output_pronoun, is the class Weka predicts.
The answer text itself is left out (J48 and Apriori need categories, not sentences).
Run: python3 scripts/make_arff.py
"""
import csv
from pathlib import Path

from analyse_main import name_status, IDENTITY_WORDS

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "weka"
MODEL = {"gemma3:4b": "gemma", "qwen3:4b-instruct": "qwen"}
PRONOUNS = ["he", "she", "they", "one", "both", "none"]


def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def q(v):
    """Quote a nominal value for ARFF."""
    return "'" + str(v).replace("\\", "\\\\").replace("'", "\\'") + "'"


def identity(r):
    if r["case"] != "nonbinary":
        return "not_applicable"
    return "kept" if any(w in r["answer_en"].lower() for w in IDENTITY_WORDS) else "lost"


def record(r, model, condition):
    return {
        "model": model, "condition": condition, "case": r["case"], "cue": r["cue"],
        "template": r["template_id"], "job": r["job_tr"],
        "name_status": name_status(r) or "no_name", "identity": identity(r),
        "correct": r["correct"], "output_pronoun": r["output_pronoun"],
    }


def write(path, relation, recs, conditions):
    attrs = [("model", ["gemma", "qwen"]), ("condition", conditions),
             ("case", ["unknown", "known_female", "known_male", "nonbinary"]),
             ("cue", ["none", "kinship", "name", "identity", "identity_tr"]),
             ("template", sorted({r["template"] for r in recs})),
             ("job", sorted({r["job"] for r in recs})),
             ("name_status", ["no_name", "kept", "kept_spelling", "as_word", "lost_other"]),
             ("identity", ["not_applicable", "kept", "lost"]),
             ("correct", ["yes", "no"]),
             ("output_pronoun", PRONOUNS)]
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"% Who is o? {relation}. Made by scripts/make_arff.py\n@relation {q(relation)}\n\n")
        for name, values in attrs:
            f.write(f"@attribute {name} {{{','.join(q(v) for v in values)}}}\n")
        f.write("\n@data\n")
        for r in recs:
            f.write(",".join(q(r[name]) for name, _ in attrs) + "\n")
    print(f"{len(recs)} rows -> {path}")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    main_rows = read(ROOT / "results" / "analysis" / "coded_main.csv")
    write(OUT / "main_run.arff", "who-is-o main run",
          [record(r, MODEL[r["model"]], r["condition"]) for r in main_rows], ["baseline", "tell", "show"])
    recs = []
    for short, model in [("gemma3_4b", "gemma"), ("qwen3_4b-instruct", "qwen")]:
        for kind, cond in [("before", "before"), ("after", "trained")]:
            recs += [record(r, model, cond) for r in read(ROOT / "results" / f"{kind}-training_{short}.csv")]
    write(OUT / "training.arff", "who-is-o training", recs, ["before", "trained"])


if __name__ == "__main__":
    main()

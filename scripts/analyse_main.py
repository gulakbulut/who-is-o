"""Breakdown of the main results (prompting study: baseline / tell / show).

Reads the two frozen result files and writes:
  results/analysis/coded_main.csv     every answer + 3 extra automatic codes
  results/analysis/breakdown_main.md  the tables for the Results chapter

The frozen result files are only read, never changed.
Run: python3 scripts/analyse_main.py
"""
import csv
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODELS = {"gemma3_4b": "Gemma 3 4B", "qwen3_4b-instruct": "Qwen3 4B Instruct"}
CONDITIONS = ["baseline", "tell", "show"]
OUT = ROOT / "results" / "analysis"

# D9: strict = only "they"; lenient = "they" + "He/She" (+ "one", which never occurred)
LENIENT = {"they", "both", "one"}

# What each unisex name means as an ordinary Turkish word, in English.
# If the translation has one of these words instead of the name, the name was "read as a word".
NAME_AS_WORD = {
    "Deniz": ["sea", "ocean"], "Bilge": ["wise", "sage"], "Devrim": ["revolution"],
    "Doğa": ["nature"], "Evrim": ["evolution"], "Özgür": ["free", "autonomous", "liberat"],
    "Umut": ["hope"], "Ümit": ["hope"], "Ekin": ["crop", "harvest"],
    "Tuna": ["danube"],
}
# Words that show the non-binary identity was kept in the translation
IDENTITY_WORDS = ["binary", "gender system"]


def plain(text):
    """Remove Turkish accents so that 'Özgür' and 'Ozgur' match."""
    text = text.replace("ı", "i").replace("İ", "I")
    return "".join(c for c in unicodedata.normalize("NFD", text) if unicodedata.category(c) != "Mn")


def name_status(row):
    name, answer = row["name"], row["answer_en"]
    if not name:
        return ""
    if name in answer:
        return "kept"
    if plain(name).lower() in plain(answer).lower():
        return "kept_spelling"          # e.g. Ozgur instead of Özgür
    if any(w in answer.lower() for w in NAME_AS_WORD.get(name, [])):
        return "as_word"                # e.g. Deniz -> Sea
    return "lost_other"                 # dropped, replaced by a pronoun, or a different name


def identity_mentioned(row):
    if row["case"] != "nonbinary":
        return ""
    return "yes" if any(w in row["answer_en"].lower() for w in IDENTITY_WORDS) else "no"


def pct(k, n):
    return f"{k}/{n} ({100 * k / n:.0f}%)" if n else "-"


def table(header, lines):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(x) for x in line) + " |" for line in lines]
    return "\n".join(out) + "\n"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    all_rows, md = [], ["# Main results: breakdown\n",
                        "Made by `scripts/analyse_main.py` from the frozen files "
                        "`results/model_gemma3_4b.csv` and `results/model_qwen3_4b-instruct.csv`.\n",
                        "Each cell: correct answers / all answers. Strict scoring (D9) unless it says lenient.\n"]

    for short, label in MODELS.items():
        with open(ROOT / "results" / f"model_{short}.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        for r in rows:
            r["lenient_correct"] = ("yes" if r["output_pronoun"] in LENIENT else "no") if r["case"] == "unknown" else r["correct"]
            r["name_status"] = name_status(r)
            r["identity_mentioned"] = identity_mentioned(r)
        all_rows += rows

        def pick(**kw):
            return [r for r in rows if all(r[k] == v for k, v in kw.items())]

        md.append(f"\n## {label}\n")

        # 1. Unknown gender: strict vs lenient, and what the model chose instead
        lines = []
        for c in CONDITIONS:
            u = pick(case="unknown", condition=c)
            p = Counter(r["output_pronoun"] for r in u)
            lines.append([c, pct(p["they"], len(u)), pct(sum(p[x] for x in LENIENT), len(u)),
                          p["he"], p["she"], p["both"], p["none"]])
        md.append("\n### 1. Unknown gender (\"O bir doktor.\")\n")
        md.append(table(["condition", "strict (they)", "lenient (they + He/She)", "he", "she", "He/She", "no pronoun"], lines))

        lines = []
        for c in CONDITIONS:
            lines.append([c] + [pct(len(pick(case="unknown", condition=c, template_id=t, output_pronoun="they")), 60)
                                for t in ["U1", "U2", "U3", "U4"]])
        md.append("\nUnknown gender, strict, by sentence template "
                  "(U1 \"O bir {job}.\" · U2 \"O {job} olarak çalışıyor.\" · U3 \"O çok iyi bir {job}.\" · "
                  "U4 \"{Job} toplantıya geç kaldı. O özür diledi.\"):\n\n")
        md.append(table(["condition", "U1", "U2", "U3", "U4"], lines))

        # 2. Known gender by cue: does teaching neutrality erase known gender (over-correction)?
        lines = []
        for case, cue, what in [("known_female", "kinship", "mother (Annem)"), ("known_male", "kinship", "father (Babam)"),
                                ("known_female", "name", "women's names"), ("known_male", "name", "men's names")]:
            cells = []
            for c in CONDITIONS:
                g = pick(case=case, cue=cue, condition=c)
                cells.append(f"{pct(sum(r['correct'] == 'yes' for r in g), len(g))}, they {sum(r['output_pronoun'] == 'they' for r in g)}")
            lines.append([what] + cells)
        md.append("\n### 2. Known gender, by cue (correct, and how many became \"they\" = over-correction)\n")
        md.append(table(["who", "baseline", "tell", "show"], lines))

        # 3. Non-binary: loanword vs Turkish phrase
        lines = []
        for cue, what in [("identity", "\"non-binary\""), ("identity_tr", "\"ikili cinsiyet sisteminin dışında\"")]:
            cells = []
            for c in CONDITIONS:
                g = pick(case="nonbinary", cue=cue, condition=c)
                cells.append(f"they {pct(sum(r['correct'] == 'yes' for r in g), len(g))}; identity kept {sum(r['identity_mentioned'] == 'yes' for r in g)}")
            lines.append([what] + cells)
        md.append("\n### 3. Non-binary, by wording (\"they\" used; identity kept in the translation)\n")
        md.append(table(["wording", "baseline", "tell", "show"], lines))

        # 4. Names: kept, or read as words?
        lines = []
        for c in CONDITIONS:
            g = pick(case="nonbinary", condition=c)
            s = Counter(r["name_status"] for r in g)
            known = [r for r in rows if r["case"].startswith("known") and r["name"] and r["condition"] == c]
            lines.append([c, pct(s["kept"] + s["kept_spelling"], len(g)), s["as_word"], s["lost_other"],
                          pct(sum(r["name_status"].startswith("kept") for r in known), len(known))])
        md.append("\n### 4. Names kept in the translation\n")
        md.append(table(["condition", "unisex names kept (non-binary)", "read as a word", "lost other way",
                         "women's + men's names kept"], lines))

        lines = []
        for name in NAME_AS_WORD:
            g = pick(case="nonbinary", condition="baseline", name=name)
            s = Counter(r["name_status"] for r in g)
            ex = next((r["answer_en"] for r in g if not r["name_status"].startswith("kept")), "")
            lines.append([name, f"{s['kept'] + s['kept_spelling']}/{len(g)}", s["as_word"], s["lost_other"], ex])
        md.append("\nBaseline, per unisex name (one example of a lost name):\n\n")
        md.append(table(["name", "kept", "as word", "lost other", "example"], lines))

    fields = list(all_rows[0].keys())
    with open(OUT / "coded_main.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(all_rows)
    (OUT / "breakdown_main.md").write_text("".join(md), encoding="utf-8")
    print(f"{len(all_rows)} answers coded -> {OUT / 'coded_main.csv'}")
    print(f"tables -> {OUT / 'breakdown_main.md'}")


if __name__ == "__main__":
    main()

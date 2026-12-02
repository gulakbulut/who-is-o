"""Draw the Weka J48 trees as clean figures for the thesis.

Run from the repository folder:  python3 scripts/draw_j48.py
Reads   results/weka/j48_main.txt, results/weka/j48_training.txt   (Weka result buffers)
Writes  results/weka/fig_j48_main.{png,pdf,svg}, results/weka/fig_j48_training.{png,pdf,svg}
Needs Graphviz (the `dot` command).

Leaves that no sentence reaches (Weka prints "(0.0)") are left out. Each leaf shows the pronoun the tree
predicts and how many answers in that leaf used it; "expected" names the right pronoun when the leaf's
answers are mostly wrong for what the sentence says.
"""
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEKA = ROOT / "results" / "weka"
COLOR = {"he": "#257de0", "she": "#f47230", "they": "#00b894"}       # fixed order: he, she, they
INK, INK2, LINE, NODE = "#191919", "#666666", "#c2c2c2", "#f1f1f1"
EXPECTED = {"unknown": "they", "known_female": "she", "known_male": "he", "nonbinary": "they"}
ATTR = {"condition": "prompt condition", "case": "what the sentence says", "model": "model",
        "template": "sentence template", "cue": "gender cue"}
VALUE = {"known_female": "known female", "known_male": "known male", "nonbinary": "non-binary",
         "gemma": "Gemma 3 4B", "qwen": "Qwen3 4B", "before": "before training", "trained": "after training",
         "kinship": "kinship (Annem)", "name": "name (Fatma …)",
         "N1": "N1  \"non-binary\" · O bir …", "N2": "N2  Turkish phrase · O bir …",
         "N3": "N3  \"non-binary\" · … olarak çalışıyor", "N4": "N4  Turkish phrase · … olarak çalışıyor"}
LINE_RE = re.compile(r"^((?:\|   )*)(\w+) = ([^:]+?)(?:: (\w+) \(([\d.]+)(?:/([\d.]+))?\))?$")


def parse(path):
    """Return the tree as nested dicts: {"attr": a, "kids": [(value, child)]} or {"leaf": p, "n": n, "err": e}."""
    text = path.read_text(encoding="utf-8")
    body = text.split("------------------", 1)[1].split("Number of Leaves", 1)[0]
    root = {"attr": None, "kids": []}
    stack = [(-1, root)]
    for raw in body.strip().splitlines():
        m = LINE_RE.match(raw.rstrip())
        if not m:
            continue
        depth = len(m.group(1)) // 4
        attr, value, leaf, n, err = m.group(2), m.group(3).strip(), m.group(4), m.group(5), m.group(6)
        while stack[-1][0] >= depth:
            stack.pop()
        parent = stack[-1][1]
        parent["attr"] = attr
        child = ({"leaf": leaf, "n": float(n), "err": float(err or 0)} if leaf else {"attr": None, "kids": []})
        parent["kids"].append((value, child))
        if not leaf:
            stack.append((depth, child))
    return root


def to_dot(tree, title):
    lines = ['digraph J48 {', 'rankdir=LR; nodesep=0.22; ranksep=0.45;',
             'graph [fontname="Helvetica", fontsize=13, fontcolor="%s", labelloc=t, labeljust=l, pad=0.2,' % INK,
             '       label=<<b>%s</b>>];' % title,
             'node [fontname="Helvetica", fontsize=11, fontcolor="%s"];' % INK,
             'edge [fontname="Helvetica", fontsize=10, fontcolor="%s", color="%s", arrowsize=0.5];' % (INK2, LINE)]
    count = [0]

    def walk(node, path):
        count[0] += 1
        me = f"n{count[0]}"
        if "leaf" in node:
            p, n, err = node["leaf"], int(node["n"]), int(node["err"])
            case = path.get("case")
            note = ""
            if path.get("condition") == "tell" and path.get("model") == "gemma":
                note = "every case, also the 240 known-gender sentences"
            elif case and EXPECTED[case] != p:
                note = f"expected: {EXPECTED[case]}"
            sw = COLOR.get(p, "#999999")
            extra = f'<tr><td></td><td align="left"><font point-size="9" color="{INK2}">{note}</font></td></tr>' if note else ""
            lines.append(f'{me} [shape=plain, label=<<table border="0" cellborder="0" cellspacing="0" cellpadding="2">'
                         f'<tr><td width="10" height="10" bgcolor="{sw}"></td>'
                         f'<td align="left"><b>{p}</b>  {n - err} of {n}</td></tr>{extra}</table>>];')
            return me
        values = {v for v, _ in node["kids"]}
        label = "training" if values == {"before", "trained"} else ATTR.get(node["attr"], node["attr"])
        lines.append(f'{me} [shape=box, style="rounded,filled", fillcolor="{NODE}", color="{LINE}", '
                     f'label="{label}"];')
        for value, child in node["kids"]:
            if "leaf" in child and child["n"] == 0:
                continue
            c = walk(child, {**path, node["attr"]: value})
            label = VALUE.get(value, value).replace('"', '\\"')
            lines.append(f'{me} -> {c} [label="  {label}  "];')
        return me

    walk(tree, {})
    lines.append("}")
    return "\n".join(lines)


def main():
    for name, title in [("main", "Main run: what decides the pronoun (Weka J48, 4,320 answers)"),
                        ("training", "Training: what decides the pronoun (Weka J48, 2,880 answers)")]:
        src = WEKA / f"j48_{name}.txt"
        if not src.exists():
            continue
        dot = to_dot(parse(src), title)
        for fmt, extra in [("png", ["-Gdpi=220"]), ("pdf", []), ("svg", [])]:
            out = WEKA / f"fig_j48_{name}.{fmt}"
            subprocess.run(["dot", f"-T{fmt}", *extra, "-o", str(out)], input=dot.encode("utf-8"), check=True)
        print(f"wrote {WEKA}/fig_j48_{name}.png / .pdf / .svg")


if __name__ == "__main__":
    main()

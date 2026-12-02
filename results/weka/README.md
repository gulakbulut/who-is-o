# Weka files

Made by `scripts/make_arff.py`. Every column is nominal (a category).

| File | Rows | What |
|---|---|---|
| `main_run.arff` | 4,320 | Main run: 2 models × 3 conditions (baseline, tell, show) × 720 sentences |
| `training.arff` | 2,880 | Training: before vs trained, 2 models × 720 sentences, same Kaggle setup |

Columns: `model`, `condition`, `case`, `cue`, `template`, `job` describe the **input**.
`name_status`, `identity`, `correct` and `output_pronoun` describe the **answer**.
`output_pronoun` is the class (he, she, they, one, both, none).

## Before you start

- Open with Weka Explorer → Preprocess → Open file.
- Turkish letters (ç, ğ, ı, ö, ş, ü) look broken? Set `fileEncoding=UTF-8` in Weka's `RunWeka.ini`, or start Weka with `-Dfile.encoding=UTF-8`.
- To look at one model: Preprocess → Filter → `unsupervised.instance.RemoveWithValues` (attribute 1, the value to remove).

## 1. J48 tree: what decides the pronoun?

1. Preprocess: tick `name_status`, `identity` and `correct` → Remove. They come from the answer, so they would give the pronoun away.
2. Classify → Choose → trees → **J48** → Cross-validation, 10 folds → class `(Nom) output_pronoun` → Start.
3. Save: right-click the result → *Save result buffer* → `results/weka/j48_main.txt`. Right-click → *Visualize tree* → screenshot for the thesis.
4. Note accuracy, kappa, the confusion matrix and the precision, recall and F1 of each class.

## 2. InfoGain: which input matters most?

Select attributes → `InfoGainAttributeEval` + `Ranker` → class `output_pronoun` → Start. Save the ranking as `infogain_main.txt`.

## 3. Apriori: which combinations go together?

1. Preprocess: remove `job` (60 values make too many small rules) and `correct`.
2. Associate → **Apriori** → click its name: `car = True` (rules that end in the class), `numRules = 20`, `minMetric = 0.9` → Start.
3. Save as `apriori_main.txt`. Read rules such as `condition=baseline case=unknown model=qwen ==> output_pronoun=he`.

Do the same with `training.arff` (file names ending in `_training`).

## Results and figures

The saved outputs are `j48_main.txt`, `infogain_main.txt`, `apriori_main.txt` and the same with `_training`.
`scripts/draw_j48.py` turns the two J48 trees into figures (`fig_j48_main` and `fig_j48_training`, as PNG, PDF
and SVG; needs Graphviz). Leaves no sentence reaches are left out; each leaf shows the predicted pronoun, how
many answers used it, and the expected pronoun where the leaf is mostly wrong.

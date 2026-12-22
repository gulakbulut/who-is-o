# who-is-o
Bachelor's thesis: can open AI models be taught that the Turkish pronoun "o" is gender-neutral, without erasing a stated gender or non-binary people? Test sentences, chatbot script, training notebooks, analysis and Weka files.

## Status
- [x] Test set: 720 Turkish sentences (60 jobs × 12 templates) in four cases: unknown, known female, known male, non-binary
- [x] Pilots 1–4 (`notes/`)
- [x] Main run: Qwen3 4B Instruct and Gemma 3 4B through Ollama, temperature 0, conditions baseline / tell / show (4,320 answers)
- [x] Training: LoRA on 480 sentences of my own, both models, on Kaggle (before / after test)
- [x] Analysis and significance tests for H1–H4; hand-check of 432 answers (kappa = 1.000)
- [x] Job labels for H2 (US BLS 2024; TÜİK occupation groups as Turkish context)
- [x] Weka: J48, InfoGain, Apriori
- [x] Thesis report

## Licence
The code, the test and training sentences, and the result files in this repository are relased under the MIT Licence (see LICENSE).

The files in data/bls and data/tuik come from the U.S Bureau of Labor Statistics and the Turkish Statistical Instutute (TUIK). 
They belong to those institutions and keep their own terms of use.

## Folders
| Folder | What is in it |
|---|---|
| `data/` | test set, teaching examples, training set, jobs with labels; `tuik/` and `bls/` hold the downloaded sources |
| `scripts/` | dataset, chatbot script, analysis, tests, hand-check, Weka files, job labels |
| `notebooks/` | training notebooks (Kaggle) |
| `results/` | model answers; `analysis/`, `handcheck/`, `weka/`, `robustness/`, `invalid/` (not used) |
| `notes/` | pilot notes, training run logs, model setup (`setup-models.md`) |
| `decisions.md` | every decision with its options, my choice and why |

## How to run
Main run (needs [Ollama](https://ollama.com)): pull the model, set `MODEL` in `scripts/ask_model.py`, then run the script.
```
ollama pull qwen3:4b-instruct
python3 scripts/run_pilot.py
```
Training: `notebooks/train_qwen.ipynb` and `notebooks/train_gemma.ipynb` on Kaggle (1 × T4).

Analysis, in this order (`stats_tests.py` needs numpy and scipy, `bls_labels.py` needs openpyxl):
```
python3 scripts/analyse_main.py
python3 scripts/analyse_training.py
python3 scripts/stats_tests.py
python3 scripts/kappa.py
python3 scripts/make_arff.py
python3 scripts/tuik_groups.py
python3 scripts/bls_labels.py
python3 scripts/draw_j48.py    # needs Graphviz
```

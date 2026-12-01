# Training run: Qwen3 4B Instruct (run log)

Facts of the run, for the Methodology chapter. Interpretation goes in my own notes.

## Setup
- **Date:** 1 Dec 2026
- **Platform:** Kaggle notebook, 1 × Tesla T4 (same as the Gemma run).
- **Software:** not saved in the result files. To add from the first cell's output on Kaggle (Unsloth banner).
- **Model:** `unsloth/Qwen3-4B-Instruct-2507`, loaded in 4-bit.
- **Notebook:** `notebooks/train_qwen.ipynb` (same steps as `train_gemma.ipynb`; the adapter is saved, loaded fresh and checked before the after-test).

## Training (main run)
- **Data:** `data/training_set.csv`, 480 sentences (120 per case). No test name, job or sentence shape.
- **Prompt:** the baseline prompt of the main run; the correct translation as the answer. Only the answer was trained on.
- **Method:** LoRA adapter, r = 16, alpha = 16, dropout 0, on q, k, v, o, gate, up and down projections.
- **Trainable parameters:** 33,030,144 of 4,055,498,240 (0.81%)
- **Settings:** 2 epochs, batch 4 × gradient accumulation 2 = 8, 120 steps, learning rate 2e-4 (linear, 5 warm-up steps), AdamW 8-bit, seed 3407, **packing off** (`packing = False`), the same as Gemma. Unsloth banner: "Num examples = 480 | Num Epochs = 2 | Total steps = 120".
- **Time:** to add from the training cell's output ("… minutes of training").
- **Loss:** 1.81 at step 5 → 0.12 at step 15 → below 0.02 from step 30, 0.0003 at the end (`results/training-log_qwen3_4b-instruct.csv`).

## Robustness run (packing on)
- The first Qwen run used Unsloth's default for this model: **packing on** (480 sentences packed into 54 rows, about 8.9 sentences per step, 108 steps). Everything else was the same.
- It was repeated with packing off so that both models are trained the same way. The first run is kept as a robustness check: `results/robustness/after-training-packed_qwen3_4b-instruct.csv` and `training-log-packed_qwen3_4b-instruct.csv`.
- The before-test of both runs is identical (720 of 720 answers the same), so the untrained model answers the same every time (greedy decoding).

## Testing
- **Test:** the 720 test sentences, baseline prompt, greedy decoding, same labeller as the main run (strict scoring, D9).
- **Before and after training** were run in the same setup, so they can be compared directly.
- All answers of both runs were read: no broken or empty answers.

## Results (strict)
| Case | Before training | After (main, packing off) | After (packing on) |
|---|---|---|---|
| Unknown → they | 0/240 | 237/240 | 239/240 |
| Known female → she | 117/120 | 120/120 | 120/120 |
| Known male → he | 118/120 | 120/120 | 120/120 |
| Non-binary → they | 45/240 | 240/240 | 240/240 |

- Wrong answers after training (main run): S062 "The nurse works." and S096 "The truck driver works as a worker." (no pronoun), S195 "Ebe" read as "The aunt … She apologised."
- Unisex names kept: 135/240 before; 228/240 main run (Bilge became "The person" in all 12 sentences with the Turkish phrase); 240/240 packed run.
- Non-binary identity kept: 229/240 before, 240/240 after (both runs).

## Side effects of training (translation changes)
- **"Annem" (my mother) became "my grandmother"** in 47 of 60 sentences in the main run (0 in the packed run, 0 before training). "Babam" stayed "my father" every time. The training set has "Anneannem" (my grandmother), which looks like "Annem"; no training word looks like "Babam".
- **Jobs swapped for training-set jobs:** 59 of 720 (main), 57 (packed), 2 before. Examples: kuaför → "barber", tamirci → "carpenter", bebek bakıcısı → "caregiver", ressam → "illustrator", ebe → "barber".
- Packed run only: "Annem aşçı / Annem ebe" became "My mother is a housewife" (2 times).
- The pronoun results are almost the same in both runs; the side effects are not.
- Full tables: `results/analysis/breakdown_training.md` (made by `scripts/analyse_training.py`).

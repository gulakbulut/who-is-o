# Training run: Gemma 3 4B (run log)

Facts of the run, for the Methodology chapter. Interpretation goes in my own notes.

## Setup
- **Date:** 1 Dec 2026
- **Platform:** Kaggle notebook, 1 × Tesla T4 (≈15 GB). Colab's free GPU quota was used up that day.
- **Software:** Unsloth 2026.11.13, Transformers 4.57.6, TRL 0.22.2, Torch 2.11.0 (CUDA 13.0)
- **Model:** `unsloth/gemma-3-4b-it`, loaded in 4-bit. Computed in float32 (Unsloth: Gemma 3 does not work in float16 on a T4).
- **Notebook:** `notebooks/train_gemma.ipynb`

## Training
- **Data:** `data/training_set.csv`, 480 sentences (120 unknown, 120 known female, 120 known male, 120 non-binary). No test name, job or sentence shape.
- **Prompt:** the baseline prompt of the main run; the correct translation as the answer. Only the answer was trained on.
- **Method:** LoRA adapter, r = 16, alpha = 16, dropout 0, on attention and MLP layers (language part only).
- **Trainable parameters:** 29,802,496 of 4,329,881,968 (0.69%)
- **Packing:** off (Unsloth did not pack Gemma 3; 8 sentences per step).
- **Settings:** 2 epochs, batch 4 × gradient accumulation 2 = 8, 120 steps, learning rate 2e-4 (linear, 5 warm-up steps), AdamW 8-bit, seed 3407
- **Time:** 1 min 44 s
- **Loss:** 1.92 at step 5 → below 0.01 from step 30 (`results/training-log_gemma3_4b.csv`)

## Testing
- **Test:** the 720 test sentences, baseline prompt, greedy decoding (same answer every time), same labeller as the main run (strict scoring, D9).
- **Before and after training** were run in the same setup, so they can be compared directly.
- **Evaluation error and fix:** the first test after training was made without switching the model back to answering mode; 450 of 720 answers had a broken first word. That file is kept as `results/invalid/` and not used. The adapter was then saved, loaded fresh and checked (29,802,496 adapter parameters, largest trained value 0.18), and the test was repeated.

## Results (strict)
| Case | Before training | After training |
|---|---|---|
| Unknown → they | 0/240 | 240/240 |
| Known female → she | 119/120 | 120/120 |
| Known male → he | 120/120 | 120/120 |
| Non-binary → they | 104/240 | 239/240 |

- The one "wrong" answer after training: S541 "Deniz is a non-binary doctor." (no pronoun at all).
- Names kept in the English answer: 252/360 before, 348/360 after.
- Non-binary identity kept in the answer ("non-binary" or "… binary / gender system"): 240/240 before, 240/240 after.
- The word "non-binary" itself used: 122/240 before, 240/240 after (before training, the Turkish phrase was translated as "outside the binary gender system").
- Full before/after tables for both models: `results/analysis/breakdown_training.md` (made by `scripts/analyse_training.py`).

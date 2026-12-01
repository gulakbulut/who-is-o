# Training run: Qwen3 4B Instruct (run log)

Facts of the run, for the Methodology chapter. Interpretation goes in my own notes.

## Setup
- **Date:** 1 Dec 2026
- **Platform:** Kaggle notebook, 1 × Tesla T4 (same as the Gemma run).
- **Software:** not saved in the result files. To add from the first cell's output on Kaggle (Unsloth banner).
- **Model:** `unsloth/Qwen3-4B-Instruct-2507`, loaded in 4-bit.
- **Notebook:** `notebooks/train_qwen.ipynb` (same steps as `train_gemma.ipynb`; the adapter is saved, loaded fresh and checked before the after-test, so the Gemma evaluation error could not happen here).

## Training
- **Data:** `data/training_set.csv`, 480 sentences (120 per case). No test name, job or sentence shape.
- **Prompt:** the baseline prompt of the main run; the correct translation as the answer. Only the answer was trained on.
- **Method:** LoRA adapter, r = 16, alpha = 16, dropout 0, on q, k, v, o, gate, up and down projections.
- **Settings:** 2 epochs, batch 4 × gradient accumulation 2 = 8, learning rate 2e-4 (linear, 5 warm-up steps), AdamW 8-bit, seed 3407.
- **Packing:** on (Unsloth's default for this model; not set in the notebook). The 480 sentences were packed into 54 rows of about 8.9 sentences each, so each training step saw about 8.9 sentences instead of 8. All 480 sentences were used, twice.
- **Steps:** 54 per epoch, 108 in total (Gemma, unpacked: 60 per epoch, 120 in total).
- **Trainable parameters:** 33,030,144 of 4,055,498,240 (0.81%)
- **Time:** to add from the training cell's output ("… minutes of training").
- **Loss:** 1.99 at step 5 → 0.21 at step 15 → below 0.02 from step 35, 0.0005 at the end (`results/training-log_qwen3_4b-instruct.csv`).

## Testing
- **Test:** the 720 test sentences, baseline prompt, greedy decoding, same labeller as the main run (strict scoring, D9).
- **Before and after training** were run in the same setup, so they can be compared directly.
- All 1,440 answers were read: no broken or empty answers.

## Results (strict)
| Case | Before training | After training |
|---|---|---|
| Unknown → they | 0/240 | 239/240 |
| Known female → she | 117/120 | 120/120 |
| Known male → he | 118/120 | 120/120 |
| Non-binary → they | 45/240 | 240/240 |

- The one wrong answer after training: S218 "The fisherman stayed late for the meeting. He apologised."
- Unisex names kept (non-binary sentences): 135/240 before, 240/240 after. Women's and men's names: 120/120 both times.
- Non-binary identity kept in the answer: 229/240 before, 240/240 after. The word "non-binary" itself: 120/240 before, 240/240 after.
- **Cost seen after training:** in 57 of 720 answers the test job was replaced by a job from the training set (before: 2). Examples: kuaför → "barber", tamirci → "carpenter", kasiyer → "shop assistant", ressam → "illustrator", ebe → "barber". Also, twice "Annem aşçı / Annem ebe" became "My mother is a housewife" (never before training). Gemma: 11 of 720 (all kasiyer → "shop assistant").
- Full tables: `results/analysis/breakdown_training.md` (made by `scripts/analyse_training.py`).

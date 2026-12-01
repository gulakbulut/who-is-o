# Robustness runs

Extra runs that are **not** the main results, kept to show how stable the main results are.

- `after-training-packed_qwen3_4b-instruct.csv`, `training-log-packed_qwen3_4b-instruct.csv`: the first Qwen training run (1 Dec 2026). Unsloth turned packing on by default for Qwen, so it trained with about 8.9 sentences per step and 108 steps instead of 8 and 120. Same data, prompt and settings otherwise. The main Qwen run (in `results/`) was repeated with `packing = False`, like Gemma. Its before-test was identical to this run's, so only the after-test and the log are kept here.

Details: `notes/training-qwen-run.md`. Comparison table: `results/analysis/breakdown_training.md`.

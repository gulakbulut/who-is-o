# Invalid run (not used in the analysis)

`after-training-v1-invalid_gemma3_4b.csv` is the first test of the trained Gemma adapter (1 Dec 2026, Kaggle).
The model was tested straight after training, without being switched back to answering mode. In 450 of 720 answers
the first word was broken ("is a doctor.", Turkish copied back, Chinese prefixes), while the rest of the sentence was
fine. The untrained test in the same run had no such answers, so this was an evaluation error, not a training result.

Fix: the adapter was saved, loaded fresh and switched to answering mode before testing again
(`results/after-training_gemma3_4b.csv`). The notebooks now do this automatically.

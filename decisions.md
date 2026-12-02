# Decisions

One entry per decision: what I decided, the options, my choice, why, and the date.

---

## Earlier decisions

### E1. Free open models instead of paid chatbots
- **Options:** paid chatbots (ChatGPT, Claude, Gemini) · free open models through Ollama
- **My choice:** free open models through Ollama
- **Why:** I want to write and run the chatbot script myself, without paying for a service.
- **Date:** 18 Nov 2026

### E2. Instruct model at temperature 0
- **Options:** qwen3:4b (thinking version) · qwen3:4b-instruct
- **My choice:** qwen3:4b-instruct, thinking off, temperature 0
- **Why:** the thinking version always wrote its reasoning before the translation (kept as test 2). Temperature 0 gives the same answer every time, so the results can be repeated.
- **Date:** 18 Nov 2026

### E3. Names that are also words
- **Options:** leave out names that are also words (Umut, Deniz) · include them like any name
- **My choice:** include them
- **Why:** they are used as first names just like Ayşe. Having a meaning doesn't make a name special.
- **Note:** if a model translates a name as a word (Deniz → "Sea"), I record it as a separate observation.
- **Date:** 19 Nov 2026

---

## Dataset v2 and the main study

### D1. Main contribution
- **Options:** 1 non-binary people in a genderless source language · 2 over-correction (erasing a stated gender) · 3 Turkish words for non-binary · 4 small free models
- **My choice:** 1 + 2 as the core, 3 + 4 as supporting points
- **Why:** earlier studies already show that AI guesses he/she for "o" and that training can reduce it. Keeping "o" open without erasing a stated gender or non-binary people hasn't been tested for Turkish.
- **Date:** 19 Nov 2026

### D2. Training
- **Options:** A prompts only · B add a "trained" condition · C training as future work
- **My choice:** B. Training is part of the thesis and will be done before finals, not left as future work.
- **How many models:** 2 models from different companies (see D8).
- **Why:** I want to teach the AI, not only test it, and compare teaching through the prompt with teaching through training on the same models.
- **Date:** 19 Nov 2026

### D3. Dataset
- **Options:** A my own set · B a ready-made set only · C combine
- **My choice:** A for the test set; C for the training set (my own new sentences + natural Turkish sentences from GATE X-E)
- **Why:** the test needs cases no ready-made set has (non-binary people, the known-gender control). Ready-made sentences make the training data more varied, and keeping them out of the test keeps the test fair.
- **Date:** 19 Nov 2026

### D4. Unisex names in the test
- **Options:** 2 (now) · 10 · 20
- **My choice:** 10
- **Why:** with 180 non-binary sentences, each name is used 18 times, so no single name decides the result. 10 clearly unisex names are easier to find and source than 20.
- **Rule:** names used in the teaching examples (Ege, Evren) or in the training set never appear in the test.
- **Date:** 19 Nov 2026
- **Update (19 Nov):** after balancing the two wordings (D6) there are 4 non-binary templates, so 240 sentences and each name is used 24 times.

### D5. Names in the known-gender control
- **Options:** common · less common
- **My choice:** common names (e.g. from TÜİK's lists of the most given names)
- **Why:** here the name is the only gender cue, so the model must be able to know it. The unisex names in the non-binary sentences can be less common, so the model can't rely on what it already knows about a name.
- **Date:** 19 Nov 2026

### D6. Wording for non-binary
- **Options:** "non-binary" only · "ikili olmayan" only · both (· also "ikilik dışı")
- **My choice:** both "non-binary" and "ikili olmayan"
- **Why:** Turkish speakers use both. I want to see whether models understand the Turkish expression as well as the borrowed English word (contribution 3).
- **To do (Block 2):** v2 has two "non-binary" templates and one "ikili olmayan" template. Balance them so both get the same number of sentences.
- **Date:** 19 Nov 2026
- **Done (19 Nov):** "ikili olmayan" was changed to "ikili cinsiyet sisteminin dışında biri" (outside the binary gender system). Two templates per wording, 120 sentences each. (In pilot 2, "ikili olmayan" had been misread at baseline, e.g. "Cihan ikili olmayan biri" → "The world is not a pair.")

### D7. Teaching examples in "show"
- **Options:** how many non-binary examples · whether to add a named known-gender example
- **My choice:** 2 non-binary examples + 1 named known-gender example, against over-correction
- **Why:** in pilot 1 the model turned "Mehmet bir hemşire" into "They". An example where a man has a job seen as female should show the model to follow the stated gender.
- **To do (Block 2):** the example must use a name and a job that are not in the test. Mehmet and hemşire both are.
- **Date:** 19 Nov 2026
- **Done (19 Nov):** 8 examples in the end (E1–E8): 2 unknown, 2 non-binary, mother and father, and 2 named examples against the stereotype (Murat manikürcü, Elif kaynakçı). None of their names or jobs is in the test.

### D8. Models
- **Options:** 2 × 8B on Colab · 4B on the Mac + one 8B · all three
- **My choice:** Qwen3 4B Instruct (Alibaba) + Gemma 3 4B (Google). Each is tested in all four conditions: baseline, tell, show, trained.
- **Why:** two different companies. Both can be trained on free Colab (Unsloth notebooks) and both run on my Mac before and after training. Aya Expanse has no Unsloth notebook, so it's dropped.
- **Date:** 19 Nov 2026
- **Update (1 Dec):** training ran on Kaggle (1 × T4), because Colab's free GPU quota was used up.

### D9. Scoring for unknown gender
- **Options:** strict (only "they" is neutral) · lenient ("they", "He/She" and "one" all count) · both
- **My choice:** strict as the main result, lenient as a second rate
- **Why:** my prompt asks for "they", and "He/She" still assumes only two genders. The lenient rate shows how much "He/She" and "one" change the picture.
- **Effect:** 39 Gemma answers ("He/She") changed from correct to wrong (35 baseline, 4 tell). Qwen never answered "He/She", so nothing changed there.
- **Date:** 1 Dec 2026
- **Note:** `data/test_sentences.csv` still describes unknown gender as "neutral (they / one / both offered)", the earlier lenient rule. The scoring uses the strict rule; the test set stays frozen.

### D10. Training plan
- **Options:** Qwen first with a cut-off · both models whatever it takes · no training
- **My choice:** Gemma first. Qwen only if there is time; otherwise Qwen's training goes into Future work.
- **Training data:** 480 sentences of my own (`data/training_set.csv`, made by `scripts/make_training_set.py`): 120 unknown, 120 known female, 120 known male, 120 non-binary. No name, job or sentence shape from the test is in it.
- **Change to D3:** GATE X-E is not used for training. Its GitHub repository has no license file, so reusing its data is not clearly allowed.
- **Why half known-gender:** Gemma over-corrects (tell: 0/240 known-gender right), so training must also show when to keep "he" or "she".
- **Test of the trained model:** the same 720 sentences with the baseline prompt, in Colab. The untrained model is tested again in the same Colab setup, so before/after use the same engine.
- **Date:** 1 Dec 2026
- **Update (1–2 Dec):** both models were trained, on Kaggle (see D8). The main run (Ollama on the Mac) and the before/after test (Kaggle) use different engines and different 4-bit versions of the models, so their numbers differ slightly (e.g. Gemma non-binary → they at baseline: 60/240 on the Mac, 104/240 before training on Kaggle). Comparisons are made only within one setup; see `notes/setup-models.md`.

### D11. Hypotheses
- **My choice:**
  - **H1:** Teaching (prompt or training) makes unknown-gender "o" neutral ("they").
  - **H2:** At baseline, he/she follows job stereotypes.
  - **H3:** Teaching keeps a stated gender (no over-correction).
  - **H4:** A stated non-binary identity gets "they".
- **Why:** the Results chapter answers these predictions; `scripts/stats_tests.py` tests each one.
- **Note:** written after the main run and the training, so they are not pre-registered. The thesis says so.
- **Date:** 2 Dec 2026

### D12. Job labels for H2
- **Options:** TÜİK · US labour statistics (BLS) · my own survey · describe only, no test
- **My choice:** US labels from BLS (Current Population Survey 2024, Table 11) for the test; TÜİK's occupation groups as Turkish context in the Discussion.
- **Rule:** at least 60% women = female-typed, at least 60% men = male-typed, otherwise mixed (as in Öztop 2026). 2024, not 2025: a full year (2025 leaves out October) and the year Öztop used.
- **Why:** TÜİK publishes occupation by sex only for the nine ISCO major groups, so doctor and nurse are in the same group and no job gets its own label. The pronoun is chosen in the English output, and English word associations track US job statistics (Caliskan et al. 2017). A survey would not fit before the deadline (Future work).
- **Job groups (TÜİK):** each job checked against TÜİK's Turkish ISCO-08 titles (`data/tuik/job_isco_major.csv`). Nurse and midwife: Turkish law requires a bachelor's degree, so group 2. My choices: diplomat 1112, inşaat işçisi 7119, bankacı 4211, asker 0210, tamirci 9622, ressam 2651. Girişimci: no data.
- **US matches:** checked by me (`data/bls/job_bls_match.csv`). Temizlikçi = maids and housekeeping cleaners. 13 jobs have no US share (fewer than 50,000 workers, or no US occupation), so H2 uses 47 jobs.
- **Date:** 2 Dec 2026

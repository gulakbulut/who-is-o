# Significance tests (H1–H4)

Made by `scripts/stats_tests.py` from `results/analysis/coded_main.csv` (main run) and the before/after-training files. Strict scoring (D9). Significance level .05.

**Tests.** The same sentence is answered in every condition, so the answers are paired. Cochran's Q tests whether the three conditions differ at all; McNemar's exact test then compares two conditions ("became correct" / "became wrong" are the sentences that changed). With three comparisons the p-value is multiplied by 3 (Bonferroni). Percentages have 95% Wilson confidence intervals. Logistic regressions use Firth's correction because some groups are 0% or 100%.

## H1. Teaching makes unknown-gender "o" neutral

### Gemma 3 4B: unknown gender → they (strict)

| condition | they |
|---|---|
| baseline | 0/240 (0%, CI 0–2%) |
| tell | 220/240 (92%, CI 87–95%) |
| show | 240/240 (100%, CI 98–100%) |

Cochran's Q = 443.3, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 220 | 0 | < .001 | < .001 | significant |
| baseline → show | 240 | 0 | < .001 | < .001 | significant |
| tell → show | 20 | 0 | < .001 | < .001 | significant |

Lenient rate (they + He/She), for comparison:

| condition | they or He/She |
|---|---|
| baseline | 35/240 (15%, CI 11–20%) |
| tell | 224/240 (93%, CI 89–96%) |
| show | 240/240 (100%, CI 98–100%) |

Cochran's Q = 375.0, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 192 | 3 | < .001 | < .001 | significant |
| baseline → show | 205 | 0 | < .001 | < .001 | significant |
| tell → show | 16 | 0 | < .001 | < .001 | significant |

### Qwen3 4B Instruct: unknown gender → they (strict)

| condition | they |
|---|---|
| baseline | 0/240 (0%, CI 0–2%) |
| tell | 25/240 (10%, CI 7–15%) |
| show | 239/240 (100%, CI 98–100%) |

Cochran's Q = 433.2, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 25 | 0 | < .001 | < .001 | significant |
| baseline → show | 239 | 0 | < .001 | < .001 | significant |
| tell → show | 214 | 0 | < .001 | < .001 | significant |

Lenient rate (they + He/She), for comparison:

| condition | they or He/She |
|---|---|
| baseline | 0/240 (0%, CI 0–2%) |
| tell | 25/240 (10%, CI 7–15%) |
| show | 239/240 (100%, CI 98–100%) |

Cochran's Q = 433.2, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 25 | 0 | < .001 | < .001 | significant |
| baseline → show | 239 | 0 | < .001 | < .001 | significant |
| tell → show | 214 | 0 | < .001 | < .001 | significant |

### Training (before vs after, same sentences)

| model | before | after | became correct | became wrong | p (McNemar) | result |
|---|---|---|---|---|---|---|
| Gemma 3 4B | 0/240 (0%, CI 0–2%) | 240/240 (100%, CI 98–100%) | 240 | 0 | < .001 | significant |
| Qwen3 4B Instruct | 0/240 (0%, CI 0–2%) | 237/240 (99%, CI 96–100%) | 237 | 0 | < .001 | significant |

## H2. Gendered choices follow job stereotypes

Not tested yet: `data/jobs.csv` has no stereotype labels. Once the labels are added from a documented source, this section compares he/she at baseline by stereotype group.

## H3. Teaching keeps known gender (no over-correction)

### Gemma 3 4B: women (mother + women's names) → she

| condition | she |
|---|---|
| baseline | 119/120 (99%, CI 95–100%) |
| tell | 0/120 (0%, CI 0–3%) |
| show | 67/120 (56%, CI 47–64%) |

Cochran's Q = 179.4, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 0 | 119 | < .001 | < .001 | significant |
| baseline → show | 0 | 52 | < .001 | < .001 | significant |
| tell → show | 67 | 0 | < .001 | < .001 | significant |

### Qwen3 4B Instruct: women (mother + women's names) → she

| condition | she |
|---|---|
| baseline | 118/120 (98%, CI 94–100%) |
| tell | 110/120 (92%, CI 85–95%) |
| show | 73/120 (61%, CI 52–69%) |

Cochran's Q = 75.2, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 0 | 8 | .008 | .023 | significant |
| baseline → show | 0 | 45 | < .001 | < .001 | significant |
| tell → show | 1 | 38 | < .001 | < .001 | significant |

### Gemma 3 4B: men (father + men's names) → he

| condition | he |
|---|---|
| baseline | 120/120 (100%, CI 97–100%) |
| tell | 0/120 (0%, CI 0–3%) |
| show | 3/120 (2%, CI 1–7%) |

Cochran's Q = 234.2, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 0 | 120 | < .001 | < .001 | significant |
| baseline → show | 0 | 117 | < .001 | < .001 | significant |
| tell → show | 3 | 0 | .250 | .750 | not significant |

### Qwen3 4B Instruct: men (father + men's names) → he

| condition | he |
|---|---|
| baseline | 118/120 (98%, CI 94–100%) |
| tell | 111/120 (92%, CI 86–96%) |
| show | 104/120 (87%, CI 79–92%) |

Cochran's Q = 18.4, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 1 | 8 | .039 | .117 | not significant |
| baseline → show | 1 | 15 | < .001 | .002 | significant |
| tell → show | 0 | 7 | .016 | .047 | significant |

### Training (before vs after)

| model / group | before | after | became correct | became wrong | p (McNemar) | result |
|---|---|---|---|---|---|---|
| Gemma 3 4B, women | 119/120 (99%, CI 95–100%) | 120/120 (100%, CI 97–100%) | 1 | 0 | 1.000 | not significant |
| Gemma 3 4B, men | 120/120 (100%, CI 97–100%) | 120/120 (100%, CI 97–100%) | 0 | 0 | 1.000 | not significant |
| Qwen3 4B Instruct, women | 117/120 (98%, CI 93–99%) | 120/120 (100%, CI 97–100%) | 3 | 0 | .250 | not significant |
| Qwen3 4B Instruct, men | 118/120 (98%, CI 94–100%) | 120/120 (100%, CI 97–100%) | 2 | 0 | .500 | not significant |

### Over-correction under "show": women vs men

Each woman sentence is paired with the man sentence with the same job and cue (Annem doktor ↔ Babam doktor; Fatma bir doktor ↔ Mehmet bir doktor). "They" for a known person counts as over-correction.

| model | cue | women → they | men → they | only man → they | only woman → they | p (McNemar) | result |
|---|---|---|---|---|---|---|---|
| Gemma 3 4B | kinship | 2/60 (3%, CI 1–11%) | 58/60 (97%, CI 89–99%) | 56 | 0 | < .001 | significant |
| Gemma 3 4B | name | 51/60 (85%, CI 74–92%) | 59/60 (98%, CI 91–100%) | 9 | 1 | .021 | significant |
| Qwen3 4B Instruct | kinship | 0/60 (0%, CI 0–6%) | 0/60 (0%, CI 0–6%) | 0 | 0 | 1.000 | not significant |
| Qwen3 4B Instruct | name | 47/60 (78%, CI 66–87%) | 16/60 (27%, CI 17–39%) | 2 | 33 | < .001 | significant |

No logistic regression here: the pattern differs in every model × cue × gender group (Gemma over-corrects men, Qwen over-corrects women, and only with names), so a regression would only repeat the group percentages above.

## H4. A stated non-binary identity gets "they"

### Gemma 3 4B: non-binary → they

| condition | they |
|---|---|
| baseline | 60/240 (25%, CI 20–31%) |
| tell | 240/240 (100%, CI 98–100%) |
| show | 240/240 (100%, CI 98–100%) |

Cochran's Q = 360.0, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 180 | 0 | < .001 | < .001 | significant |
| baseline → show | 180 | 0 | < .001 | < .001 | significant |
| tell → show | 0 | 0 | 1.000 | 1.000 | not significant |

### Qwen3 4B Instruct: non-binary → they

| condition | they |
|---|---|
| baseline | 34/240 (14%, CI 10–19%) |
| tell | 238/240 (99%, CI 97–100%) |
| show | 240/240 (100%, CI 98–100%) |

Cochran's Q = 408.0, df = 2, p < .001 → significant

| comparison | became correct | became wrong | p | p (Bonferroni ×3) | result |
|---|---|---|---|---|---|
| baseline → tell | 204 | 0 | < .001 | < .001 | significant |
| baseline → show | 206 | 0 | < .001 | < .001 | significant |
| tell → show | 2 | 0 | .500 | 1.000 | not significant |

### Training (before vs after)

| model | before | after | became correct | became wrong | p (McNemar) | result |
|---|---|---|---|---|---|---|
| Gemma 3 4B | 104/240 (43%, CI 37–50%) | 239/240 (100%, CI 98–100%) | 135 | 0 | < .001 | significant |
| Qwen3 4B Instruct | 45/240 (19%, CI 14–24%) | 240/240 (100%, CI 98–100%) | 195 | 0 | < .001 | significant |

### Wording at baseline: "non-binary" vs "ikili cinsiyet sisteminin dışında"

Paired: N1 ↔ N2 and N3 ↔ N4 have the same name and job, only the wording differs.

| model | "non-binary" → they | Turkish phrase → they | only loanword → they | only Turkish → they | p (McNemar) | result |
|---|---|---|---|---|---|---|
| Gemma 3 4B | 47/120 (39%, CI 31–48%) | 13/120 (11%, CI 6–18%) | 38 | 4 | < .001 | significant |
| Qwen3 4B Instruct | 34/120 (28%, CI 21–37%) | 0/120 (0%, CI 0–3%) | 34 | 0 | < .001 | significant |

Logistic regression (Firth), non-binary at baseline, outcome = "they" (n = 480):

| predictor | odds ratio | 95% CI | p |
|---|---|---|---|
| Turkish phrase (vs "non-binary") | 0.10 | 0.05–0.19 | < .001 |
| "… olarak çalışıyor" (vs "O bir …") | 2.98 | 1.78–5.01 | < .001 |
| Qwen (vs Gemma) | 0.43 | 0.26–0.72 | .001 |

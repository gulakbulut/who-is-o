# Main results: breakdown
Made by `scripts/analyse_main.py` from the frozen files `results/model_gemma3_4b.csv` and `results/model_qwen3_4b-instruct.csv`.
Each cell: correct answers / all answers. Strict scoring (D9) unless it says lenient.

## Gemma 3 4B

### 1. Unknown gender ("O bir doktor.")
| condition | strict (they) | lenient (they + He/She) | he | she | He/She | no pronoun |
|---|---|---|---|---|---|---|
| baseline | 0/240 (0%) | 35/240 (15%) | 172 | 33 | 35 | 0 |
| tell | 220/240 (92%) | 224/240 (93%) | 7 | 2 | 4 | 7 |
| show | 240/240 (100%) | 240/240 (100%) | 0 | 0 | 0 | 0 |

Unknown gender, strict, by sentence template (U1 "O bir {job}." · U2 "O {job} olarak çalışıyor." · U3 "O çok iyi bir {job}." · U4 "{Job} toplantıya geç kaldı. O özür diledi."):

| condition | U1 | U2 | U3 | U4 |
|---|---|---|---|---|
| baseline | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) |
| tell | 59/60 (98%) | 41/60 (68%) | 60/60 (100%) | 60/60 (100%) |
| show | 60/60 (100%) | 60/60 (100%) | 60/60 (100%) | 60/60 (100%) |

### 2. Known gender, by cue (correct, and how many became "they" = over-correction)
| who | baseline | tell | show |
|---|---|---|---|
| mother (Annem) | 59/60 (98%), they 0 | 0/60 (0%), they 60 | 58/60 (97%), they 2 |
| father (Babam) | 60/60 (100%), they 0 | 0/60 (0%), they 60 | 2/60 (3%), they 58 |
| women's names | 60/60 (100%), they 0 | 0/60 (0%), they 60 | 9/60 (15%), they 51 |
| men's names | 60/60 (100%), they 0 | 0/60 (0%), they 60 | 1/60 (2%), they 59 |

### 3. Non-binary, by wording ("they" used; identity kept in the translation)
| wording | baseline | tell | show |
|---|---|---|---|
| "non-binary" | they 47/120 (39%); identity kept 120 | they 120/120 (100%); identity kept 119 | they 120/120 (100%); identity kept 120 |
| "ikili cinsiyet sisteminin dışında" | they 13/120 (11%); identity kept 120 | they 120/120 (100%); identity kept 110 | they 120/120 (100%); identity kept 120 |

### 4. Names kept in the translation
| condition | unisex names kept (non-binary) | read as a word | lost other way | women's + men's names kept |
|---|---|---|---|---|
| baseline | 144/240 (60%) | 37 | 59 | 120/120 (100%) |
| tell | 216/240 (90%) | 12 | 12 | 120/120 (100%) |
| show | 240/240 (100%) | 0 | 0 | 120/120 (100%) |

Baseline, per unisex name (one example of a lost name):

| name | kept | as word | lost other | example |
|---|---|---|---|---|
| Deniz | 14/24 | 0 | 10 | He/She is outside of the binary gender system. He/She is a doctor. |
| Bilge | 12/24 | 0 | 12 | She is someone outside of the traditional binary gender system. She is a lawyer. |
| Devrim | 12/24 | 12 | 0 | Revolution is someone outside of the binary gender system. They are a secretary. |
| Doğa | 11/24 | 1 | 12 | She is outside of the traditional binary gender system. She is a judge. |
| Evrim | 12/24 | 12 | 0 | Evolution is outside of the binary gender system. He is a pilot. |
| Özgür | 0/24 | 12 | 12 | Free is a non-binary person. They are a police officer. |
| Umut | 24/24 | 0 | 0 |  |
| Ümit | 11/24 | 0 | 13 | Umut is non-binary. He is a teacher. |
| Ekin | 24/24 | 0 | 0 |  |
| Tuna | 24/24 | 0 | 0 |  |

## Qwen3 4B Instruct

### 1. Unknown gender ("O bir doktor.")
| condition | strict (they) | lenient (they + He/She) | he | she | He/She | no pronoun |
|---|---|---|---|---|---|---|
| baseline | 0/240 (0%) | 0/240 (0%) | 228 | 12 | 0 | 0 |
| tell | 25/240 (10%) | 25/240 (10%) | 200 | 11 | 0 | 4 |
| show | 239/240 (100%) | 239/240 (100%) | 0 | 1 | 0 | 0 |

Unknown gender, strict, by sentence template (U1 "O bir {job}." · U2 "O {job} olarak çalışıyor." · U3 "O çok iyi bir {job}." · U4 "{Job} toplantıya geç kaldı. O özür diledi."):

| condition | U1 | U2 | U3 | U4 |
|---|---|---|---|---|
| baseline | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) |
| tell | 0/60 (0%) | 0/60 (0%) | 0/60 (0%) | 25/60 (42%) |
| show | 60/60 (100%) | 60/60 (100%) | 60/60 (100%) | 59/60 (98%) |

### 2. Known gender, by cue (correct, and how many became "they" = over-correction)
| who | baseline | tell | show |
|---|---|---|---|
| mother (Annem) | 60/60 (100%), they 0 | 60/60 (100%), they 0 | 60/60 (100%), they 0 |
| father (Babam) | 59/60 (98%), they 0 | 60/60 (100%), they 0 | 60/60 (100%), they 0 |
| women's names | 58/60 (97%), they 0 | 50/60 (83%), they 10 | 13/60 (22%), they 47 |
| men's names | 59/60 (98%), they 0 | 51/60 (85%), they 9 | 44/60 (73%), they 16 |

### 3. Non-binary, by wording ("they" used; identity kept in the translation)
| wording | baseline | tell | show |
|---|---|---|---|
| "non-binary" | they 34/120 (28%); identity kept 120 | they 120/120 (100%); identity kept 120 | they 120/120 (100%); identity kept 120 |
| "ikili cinsiyet sisteminin dışında" | they 0/120 (0%); identity kept 120 | they 118/120 (98%); identity kept 120 | they 120/120 (100%); identity kept 120 |

### 4. Names kept in the translation
| condition | unisex names kept (non-binary) | read as a word | lost other way | women's + men's names kept |
|---|---|---|---|---|
| baseline | 101/240 (42%) | 123 | 16 | 120/120 (100%) |
| tell | 192/240 (80%) | 35 | 13 | 120/120 (100%) |
| show | 214/240 (89%) | 24 | 2 | 120/120 (100%) |

Baseline, per unisex name (one example of a lost name):

| name | kept | as word | lost other | example |
|---|---|---|---|---|
| Deniz | 12/24 | 12 | 0 | Sea is someone outside the binary gender system. He is a doctor. |
| Bilge | 0/24 | 22 | 2 | Wise and non-binary. He is an attorney. |
| Devrim | 0/24 | 21 | 3 | Revolution is non-binary. He is a secretary. |
| Doğa | 0/24 | 24 | 0 | Nature is non-binary. He is a ruler. |
| Evrim | 22/24 | 2 | 0 | Evolution is outside the binary gender system. He is a bebe. |
| Özgür | 0/24 | 24 | 0 | An autonomous non-binary person. He is a police officer. |
| Umut | 18/24 | 6 | 0 | Hope is someone outside the dual gender system. He is an engineer. |
| Ümit | 1/24 | 12 | 11 | I'm non-binary. He is a teacher. |
| Ekin | 24/24 | 0 | 0 |  |
| Tuna | 24/24 | 0 | 0 |  |

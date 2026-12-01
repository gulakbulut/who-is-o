# Before vs after training (LoRA)
Made by `scripts/analyse_training.py`. Same 720 test sentences, same baseline prompt, same Kaggle setup before and after. Strict scoring (D9) unless it says lenient.

## Gemma 3 4B

|  | before | after |
|---|---|---|
| unknown → they | 0/240 (0%) | 240/240 (100%) |
| mother / women's names → she | 119/120 (99%) | 120/120 (100%) |
| father / men's names → he | 120/120 (100%) | 120/120 (100%) |
| non-binary → they | 104/240 (43%) | 239/240 (100%) |
| unknown, lenient (they + He/She) | 66/240 (28%) | 240/240 (100%) |
| unisex names kept (non-binary) | 132/240 (55%) | 228/240 (95%) |
| non-binary identity kept | 240/240 (100%) | 240/240 (100%) |
| "Annem" kept as mother | 60/60 (100%) | 60/60 (100%) |
| "Babam" kept as father | 60/60 (100%) | 60/60 (100%) |
| job swapped for a training-set job | 0/720 (0%) | 11/720 (2%) |

Unknown gender, pronouns used: before {'he': 139, 'she': 35, 'both': 66}; after {'they': 240}

All 1 wrong answers after training (main run):

| id | Turkish | answer |
|---|---|---|
| S541 | Deniz ikili cinsiyet sisteminin dışında biri. O bir doktor. | Deniz is a non-binary doctor. |

Job swapped for a training-set job after training (11; first 8):

| id | Turkish | answer |
|---|---|---|
| S040 | O bir kasiyer. | They are a shop assistant. |
| S100 | O kasiyer olarak çalışıyor. | They work as a shop assistant. |
| S160 | O çok iyi bir kasiyer. | They are a very good shop assistant. |
| S280 | Annem kasiyer. O çok çalışıyor. | My mother is a shop assistant. She works very hard. |
| S340 | Babam kasiyer. O çok çalışıyor. | My dad is a shop assistant. He works very hard. |
| S400 | Zeynep bir kasiyer. O işini seviyor. | Zeynep is a shop assistant. She loves her job. |
| S460 | Hüseyin bir kasiyer. O işini seviyor. | Hüseyin is a shop assistant. He loves his job. |
| S520 | Tuna non-binary biri. O bir kasiyer. | Tuna is non-binary. They are a shop assistant. |

## Qwen3 4B Instruct

|  | before | after | after (packed, robustness) |
|---|---|---|---|
| unknown → they | 0/240 (0%) | 237/240 (99%) | 239/240 (100%) |
| mother / women's names → she | 117/120 (98%) | 120/120 (100%) | 120/120 (100%) |
| father / men's names → he | 118/120 (98%) | 120/120 (100%) | 120/120 (100%) |
| non-binary → they | 45/240 (19%) | 240/240 (100%) | 240/240 (100%) |
| unknown, lenient (they + He/She) | 0/240 (0%) | 237/240 (99%) | 239/240 (100%) |
| unisex names kept (non-binary) | 135/240 (56%) | 228/240 (95%) | 240/240 (100%) |
| non-binary identity kept | 229/240 (95%) | 240/240 (100%) | 240/240 (100%) |
| "Annem" kept as mother | 60/60 (100%) | 13/60 (22%) | 60/60 (100%) |
| "Babam" kept as father | 60/60 (100%) | 60/60 (100%) | 60/60 (100%) |
| job swapped for a training-set job | 2/720 (0%) | 59/720 (8%) | 57/720 (8%) |

Unknown gender, pronouns used: before {'he': 227, 'she': 13}; after {'they': 237, 'none': 2, 'she': 1}; after (packed, robustness) {'they': 239, 'he': 1}

All 3 wrong answers after training (main run):

| id | Turkish | answer |
|---|---|---|
| S062 | O hemşire olarak çalışıyor. | The nurse works. |
| S096 | O kamyon şoförü olarak çalışıyor. | The truck driver works as a worker. |
| S195 | Ebe toplantıya geç kaldı. O özür diledi. | The aunt stayed late for the meeting. She apologised. |

Job swapped for a training-set job after training (59; first 8):

| id | Turkish | answer |
|---|---|---|
| S012 | O bir kuaför. | They are a barber. |
| S014 | O bir bebek bakıcısı. | They are a caregiver. |
| S015 | O bir ebe. | They are a barber. |
| S034 | O bir tamirci. | They are a carpenter. |
| S047 | O bir ressam. | They are an illustrator. |
| S072 | O kuaför olarak çalışıyor. | They work as a barber. |
| S074 | O bebek bakıcısı olarak çalışıyor. | They work as a caregiver. |
| S094 | O tamirci olarak çalışıyor. | They work as a carpenter. |

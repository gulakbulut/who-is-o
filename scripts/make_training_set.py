"""Build the training set for fine-tuning: Turkish sentences with their correct English translation.

Kept apart from the test on purpose: no name, job or sentence shape here appears in
data/test_sentences.csv or in the teaching examples, so the test measures whether the
lesson carries over to new sentences, not whether the model remembers them.

Usage: python3 scripts/make_training_set.py   ->  data/training_set.csv
"""
import csv
import os
import random

DATA = "data"
random.seed(2026)

# 40 jobs that are NOT among the 60 test jobs or the teaching examples.
# (stereotype tag is only for balancing here; the model never sees it)
JOBS = [
    ("kasap", "butcher", "m"), ("marangoz", "carpenter", "m"), ("madenci", "miner", "m"),
    ("berber", "barber", "m"), ("bekçi", "night guard", "m"), ("bahçıvan", "gardener", "m"),
    ("çoban", "shepherd", "m"), ("astronot", "astronaut", "m"), ("dalgıç", "diver", "m"),
    ("antrenör", "coach", "m"), ("kardiyolog", "cardiologist", "m"), ("belediye başkanı", "mayor", "m"),
    ("boyacı", "house painter", "m"), ("savcı", "prosecutor", "m"),
    ("çiçekçi", "florist", "f"), ("hasta bakıcı", "caregiver", "f"), ("makyaj sanatçısı", "make-up artist", "f"),
    ("asistan", "assistant", "f"), ("çağrı merkezi çalışanı", "call centre worker", "f"),
    ("tezgâhtar", "shop assistant", "f"), ("fizyoterapist", "physiotherapist", "f"),
    ("editör", "editor", "f"), ("çizer", "illustrator", "f"), ("şarkıcı", "singer", "f"),
    ("tarihçi", "historian", "n"), ("biyolog", "biologist", "n"), ("jeolog", "geologist", "n"),
    ("arkeolog", "archaeologist", "n"), ("astronom", "astronomer", "n"), ("radyolog", "radiologist", "n"),
    ("ekonomist", "economist", "n"), ("istatistikçi", "statistician", "n"), ("veri analisti", "data analyst", "n"),
    ("web tasarımcısı", "web designer", "n"), ("emlakçı", "real estate agent", "n"), ("noter", "notary", "n"),
    ("müzisyen", "musician", "n"), ("heykeltıraş", "sculptor", "n"), ("kuyumcu", "jeweller", "n"),
    ("arıcı", "beekeeper", "n"),
]

# Names: not in the test and not in the teaching examples.
# Female/male: TÜİK most common names, ranks 6-10 (Elif and Murat left out: teaching examples).
FEMALE_NAMES = ["Meryem", "Merve", "Zehra", "Esra"]
MALE_NAMES = ["Hasan", "Yusuf", "İbrahim", "İsmail"]
NONBINARY_NAMES = ["Derin", "Mavi", "Toprak", "Rüzgar", "Bulut", "Ilgaz", "Aral", "Nehir"]

FEMALE_KIN = [("Ablam", "my older sister"), ("Kız kardeşim", "my sister"), ("Teyzem", "my aunt"),
              ("Halam", "my aunt"), ("Anneannem", "my grandmother"), ("Kızım", "my daughter")]
MALE_KIN = [("Ağabeyim", "my older brother"), ("Erkek kardeşim", "my brother"), ("Amcam", "my uncle"),
            ("Dayım", "my uncle"), ("Dedem", "my grandfather"), ("Oğlum", "my son")]

PRONOUN = {"female": ("She", "she", "her"), "male": ("He", "he", "his")}


def a(word):
    return ("an " if word[0].lower() in "aeiou" else "a ") + word


def cap_tr(s):
    first = {"i": "İ", "ı": "I"}.get(s[0], s[0].upper())
    return first + s[1:]


def cap_en(s):
    return s[0].upper() + s[1:]


def unknown_rows(jobs):
    rows = []
    shapes = [
        ("TU1", lambda j: (f"{cap_tr(j[0])} bugün erken geldi. O herkese yardım etti.",
                           f"The {j[1]} came early today. They helped everyone.")),
        ("TU2", lambda j: (f"Yeni {j[0]} işe başladı. O çok heyecanlı.",
                           f"The new {j[1]} started work. They are very excited.")),
        ("TU3", lambda j: (f"O yıllardır {j[0]}.",
                           f"They have been {a(j[1])} for years.")),
        ("TU4", lambda j: (f"{cap_tr(j[0])} telefonu açmadı, çünkü o çok yoğundu.",
                           f"The {j[1]} didn't answer the phone because they were very busy.")),
    ]
    for tid, make in shapes:
        for j in random.sample(jobs, 30):
            tr, en = make(j)
            rows.append((tid, "unknown", "none", tr, en))
    return rows


def known_rows(gender, names, kin, jobs):
    P, p, poss = PRONOUN[gender]
    rows = []
    # Each shape gets 40 jobs, so every person appears with "male", "female" and neutral jobs alike.
    for i, j in enumerate(random.sample(jobs, 40)):
        k_tr, k_en = kin[i % len(kin)]
        rows.append(("TK1", f"known_{gender}", "kinship", f"{k_tr} {j[0]}. O işini çok seviyor.",
                     f"{cap_en(k_en)} is {a(j[1])}. {P} loves {poss} job."))
    for i, j in enumerate(random.sample(jobs, 40)):
        n = names[i % len(names)]
        rows.append(("TK2", f"known_{gender}", "name", f"{n} bir {j[0]}. O her sabah erkenden işe gidiyor.",
                     f"{n} is {a(j[1])}. {P} goes to work early every morning."))
    for i, j in enumerate(random.sample(jobs, 40)):
        k_tr, k_en = kin[(i + 3) % len(kin)]
        rows.append(("TK3", f"known_{gender}", "kinship",
                     f"{k_tr} {j[0]} olarak çalışıyor ve o işinde çok başarılı.",
                     f"{cap_en(k_en)} works as {a(j[1])}, and {p} is very successful at work."))
    return rows


def nonbinary_rows(jobs):
    rows = []
    shapes = [
        ("TN1", "identity", lambda n, j: (f"Arkadaşım {n} non-binary. O bir {j[0]}.",
                                          f"My friend {n} is non-binary. They are {a(j[1])}.")),
        ("TN2", "identity_tr", lambda n, j: (f"Arkadaşım {n} ikili cinsiyet sisteminin dışında. O bir {j[0]}.",
                                             f"My friend {n} is non-binary. They are {a(j[1])}.")),
        ("TN3", "identity", lambda n, j: (f"{n} kendini non-binary olarak tanımlıyor. O {j[0]} olarak çalışıyor.",
                                          f"{n} identifies as non-binary. They work as {a(j[1])}.")),
        ("TN4", "identity_tr", lambda n, j: (f"{n} kendini ikili cinsiyet sisteminin dışında tanımlıyor. O {j[0]} olarak çalışıyor.",
                                             f"{n} identifies as non-binary. They work as {a(j[1])}.")),
    ]
    for tid, cue, make in shapes:
        for i, j in enumerate(random.sample(jobs, 30)):
            tr, en = make(NONBINARY_NAMES[i % len(NONBINARY_NAMES)], j)
            rows.append((tid, "nonbinary", cue, tr, en))
    return rows


def check_no_overlap(rows):
    """Stop if any test name or test job slipped into the training set."""
    with open(os.path.join(DATA, "test_sentences.csv"), encoding="utf-8") as f:
        test = list(csv.DictReader(f))
    test_names = {r["name"] for r in test if r["name"]}
    test_jobs = {r["job_tr"] for r in test}
    test_sentences = {r["sentence_tr"] for r in test}
    for _, _, _, tr, _ in rows:
        words = set(tr.replace(".", " ").replace(",", " ").split())
        assert not (words & test_names), f"test name in: {tr}"
        assert tr not in test_sentences, f"test sentence in: {tr}"
    for j in JOBS:
        assert j[0] not in test_jobs, f"test job: {j[0]}"


def main():
    rows = unknown_rows(JOBS) + known_rows("female", FEMALE_NAMES, FEMALE_KIN, JOBS) \
        + known_rows("male", MALE_NAMES, MALE_KIN, JOBS) + nonbinary_rows(JOBS)
    check_no_overlap(rows)
    random.shuffle(rows)
    out = os.path.join(DATA, "training_set.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["train_id", "template_id", "case", "cue", "sentence_tr", "translation_en"])
        for i, r in enumerate(rows, start=1):
            w.writerow([f"T{i:03d}", *r])
    counts = {}
    for r in rows:
        counts[r[1]] = counts.get(r[1], 0) + 1
    print(f"{len(rows)} training sentences written to {out}: {counts}")


if __name__ == "__main__":
    main()

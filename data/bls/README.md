# BLS: share of women by detailed occupation (USA)

`cpsaat11_2024.xlsx` is the original download, unchanged.

- **Source:** U.S. Bureau of Labor Statistics, Current Population Survey, annual averages 2024,
  Table 11 "Employed persons by detailed occupation, sex, race, and Hispanic or Latino ethnicity"
- **Link:** https://www.bls.gov/cps/data/aa2024/cpsaat11.xlsx (downloaded 2 Dec 2026)
- **Why 2024:** a full year (the 2025 averages leave out October 2025), and the year Öztop (2026) used
- **Dash:** no value is published where fewer than 50,000 people are employed in an occupation

`job_bls_match.csv` matches each of the 60 test jobs to one or more BLS rows (checked by the author, 2 Dec 2026).
`scripts/bls_labels.py` turns the matches into `job_us_labels.csv`: at least 60% women = female-typed,
at least 60% men = male-typed, otherwise mixed (rule from Öztop 2026). A job matched to several rows gets the
pooled share of the rows with a published value; a job with no published value gets "no data".

Why US data for H2: the pronoun is chosen in the English output, and English-language word associations
track US occupational statistics (Caliskan et al. 2017). TÜİK publishes occupation by sex only for nine
broad groups (see `data/tuik/`), so no Turkish label per job exists.

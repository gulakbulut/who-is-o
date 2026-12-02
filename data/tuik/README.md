# TÜİK: employed persons by occupation group and sex

`meslek_gruplarina_gore_istihdam_2021Q1-2026Q3.csv` is the original download, unchanged.

- **Source:** TÜİK (Turkish Statistical Institute), Household Labour Force Survey (Hanehalkı İşgücü Araştırması),
  table "Meslek Gruplarına Göre İstihdam Edilenler", dataset `TR,DF_ISGUCU_CEYREK_MESLEK_ISTIHDAM_C,1.0`
- **Link:** https://veriportali.tuik.gov.tr/tr/databrowser/tuik/TR,DF_ISGUCU_CEYREK_MESLEK_ISTIHDAM_C,1.0
- **Downloaded:** 2 Dec 2026 (latest quarter in the file: 2026-Q3)
- **Coverage:** Türkiye, age 15+, quarterly 2021-Q1 to 2026-Q3, not seasonally adjusted, thousands of persons
- **Detail:** the nine ISCO-08 major groups (1-digit) plus total, by sex (Toplam / Erkek / Kadın).
  Armed forces (ISCO group 0) are not in the table. This is the finest occupation detail TÜİK publishes
  by sex: the portal's "Meslek Grubu" filter offers only these ten values.
- **Format:** semicolon-separated, UTF-8 with BOM. The value is in the column `Gözlem Değeri`.

`job_isco_major.csv` assigns each of the 60 test jobs to one ISCO-08 major group (proposal, see the notes column).
`scripts/tuik_groups.py` uses both files.

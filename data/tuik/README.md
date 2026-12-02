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

`isco88_isco08_donusum_tablosu.xlsx` is TÜİK's ISCO-88 to ISCO-08 conversion table with the Turkish titles
(all 436 ISCO-08 unit groups), downloaded 2 Dec 2026 from
https://siniflama.tuik.gov.tr/CorrespondenceTab/CorrespondenceTabDetay?donusumId=140&kaynakSurumId=5&hedefSurumId=210&donusumAdi=ISCO%2088%20-%20ISCO%2008

`job_isco_major.csv` gives each of the 60 test jobs an ISCO-08 code and major group (first digit), checked
against those Turkish titles. The `basis` column says how:
- TÜİK title: the job word is in the title (a plain word takes the general title, e.g. Sekreterler (genel))
- TÜİK titles, same group: several titles fit, all in one group (e.g. doktor: 2211 and 2212)
- TÜİK title by meaning: the word is not in the title, but the title names the same job (e.g. CEO: 1120)
- TÜİK title + law: two titles in different groups fit, Turkish law decides (nurse, midwife: bachelor's degree)
- TÜİK title, author's choice: decided by the author
- needs decision: two titles in different groups fit, not decided yet
- no data found: no ISCO occupation
Group 0 (armed forces: asker) and girişimci (not an occupation) have no share of women in the TÜİK table.
`scripts/tuik_groups.py` uses both files.

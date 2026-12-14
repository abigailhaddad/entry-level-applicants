# Entry-level federal job applicants

Numbers and charts for a blog post on application counts and hiring outcomes for entry-level federal jobs
(professional or administrative, starting at GS-5 or GS-7).

- `analysis/post_numbers.ipynb` computes every number and chart in the post, in the post's order, and checks the
  post's wording against the data. Its last cells fill `drafts/post_template.md` to write the current draft
  (`drafts/entry_post_draft_v14.md`). They fail if the template contains a number the notebook didn't compute, if the
  notebook computes a number the post doesn't use, or if `drafts/charts/` holds a chart the post doesn't show. A final
  cell recounts the main numbers a second way, in SQL straight from the raw files.
- `analysis/lib.py` reads and tags the data (grade level, occupational category, location type).
- `analysis/gsa_pull.py` downloads the GSA dataset.

To change the post, edit the template and rerun the notebook. Don't edit the draft by hand.

## Data

Everything the notebook reads is public. `pip install -r requirements.txt`, run `python analysis/gsa_pull.py` once,
then run the notebook. It downloads the rest and checks each download against the copy the post's numbers came from.

- **GSA/OPM Federal Hiring Assessments and Selection Outcome Dataset** (data.gov): `analysis/gsa_pull.py` downloads it
  to `analysis/cache/gsa.parquet`.
- **OPM hiring dashboard table**, refresh of October 1, 2026: `data/usas_source.parquet` from the Hugging Face dataset
  `abigailhaddad/opm-hiring-dashboard`, pinned to that refresh's revision.
- **USAJOBS postings**: monthly files in the Hugging Face dataset `abigailhaddad/usajobs-scraping`, pinned to a
  revision (`HF_REVISION` in `lib.py`).
- **Census places and OMB metro and micro areas**: downloaded from www2.census.gov (URLs in `lib.py`).
- **OPM occupational categories** (`analysis/data/patco_by_series.csv`): each series' most common PATCO category in
  OPM's EHRI workforce data, September 2024.
- **OPM education tiers** (`analysis/data/opm_series_tiers.json`): from
  [opm-educ-req](https://github.com/abigailhaddad/opm-educ-req), built from OPM's qualification standards.
- **BLS Occupational Employment and Wage Statistics**, May 2023: the 10th-percentile wages are copied into the notebook,
  with a link to each page.

`analysis/cache/` (downloads) is not committed.

## Method

- Applications are applications, not people. A selection isn't a hire.
- Entry level: lowest grade on the posting GS-5 to 7, in a series whose most common OPM category is professional or
  administrative. Applications and selections: postings open to the public only.
- Location: the posting's listed places matched to Census places, then to OMB's metro and micro areas. "National" means
  remote, location negotiable, or five or more places.
- Twin postings: agencies often post one job twice at once (public and internal) and select from one. A job counts as
  filled if anyone was selected off either: GSA's linked-announcement flag, or matching agency, series, grade, title and
  dates in OPM's table. Applications per selection use only the public posting. In USAJOBS, twin postings count as one
  job, public if any of them is.
- What explains application counts: Poisson regression with bureau and fiscal-year fixed effects, standard errors
  clustered by bureau. The notebook also fits OLS on log(1 + applications).

## Weaknesses

- GSA's data covers only part of USAJOBS public GS postings and ends in December 2023. OPM's table covers far fewer, and
  fewer still after fiscal 2024 (Defense and VA mostly missing). The notebook prints the coverage by fiscal year.
- Many postings leave USAJOBS's number-of-openings field blank, so counts of big national postings are a floor.
- BLS wages cover workers at every experience level, and the occupation matches are approximate.
- Postings that aren't Census places (some military bases, unincorporated places) are placed by hand by county or left
  unmatched.

## Charts

![Applications per posting by grade](drafts/charts/entry_spread.png)
![Median applications by location and grade](drafts/charts/entry_where.png)
![Big national postings: share of postings and selections](drafts/charts/entry_big.png)
![Regression](drafts/charts/entry_regression.png)
![Share filled by grade](drafts/charts/entry_filled.png)
![Entry-level jobs posted by who can apply](drafts/charts/entry_jobs_trend.png)

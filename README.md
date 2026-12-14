# Entry-level federal job applicants

Code and charts for a blog post on how many people apply to entry-level federal jobs, and how often those jobs get
filled. Entry level here means professional or administrative jobs that start at GS-5 or GS-7.

`analysis/post_numbers.ipynb` computes every number and chart in the post. It fills in `drafts/post_template.md` to
write the draft (`drafts/entry_post_draft_v14.md`), and stops with an error if the template has a number the notebook
didn't compute. Its last cell recounts the main numbers a second way, in SQL. `analysis/lib.py` loads and tags the data.

To change the post, edit the template and rerun the notebook.

## Running it

```
pip install -r requirements.txt
python analysis/gsa_pull.py
jupyter nbconvert --to notebook --execute analysis/post_numbers.ipynb
```

The notebook downloads everything else and checks each file against the copy the post used.

## Data

- GSA/OPM Federal Hiring Assessments and Selection Outcome Dataset (data.gov): applications and selections per
  posting. `gsa_pull.py` downloads it.
- OPM's hiring dashboard table, from the Hugging Face dataset `abigailhaddad/opm-hiring-dashboard`.
- USAJOBS postings, from the Hugging Face dataset `abigailhaddad/usajobs-scraping`.
- Census places and OMB metro areas, from census.gov.
- OPM occupational categories (`analysis/data/patco_by_series.csv`) and education requirements
  (`analysis/data/opm_series_tiers.json`, from [opm-educ-req](https://github.com/abigailhaddad/opm-educ-req)).
- BLS wage estimates, copied into the notebook with links.

## Method

- Counts are applications, not people, and a selection isn't a hire.
- Applications and selections come from postings open to the public.
- Location comes from matching each posting's places to Census places and OMB metro areas. National means remote,
  negotiable, or five or more places.
- Agencies often post the same job publicly and internally at once. A job counts as filled if someone was selected
  off either posting.
- The regression is a Poisson model comparing postings at the same agency in the same year.

## Weaknesses

- GSA's data covers only part of USAJOBS public postings and stops in 2023. OPM's table covers far fewer.
- Many postings leave the number of openings blank, so the count of big national postings is a floor.
- BLS wages cover workers at every experience level, and the occupation matches are rough.
- Some places, like military bases, aren't Census places. They're placed by county or left out.

## Charts

![Applications per posting by grade](drafts/charts/entry_spread.png)
![Median applications by location and grade](drafts/charts/entry_where.png)
![Big national postings](drafts/charts/entry_big.png)
![Regression](drafts/charts/entry_regression.png)
![Share filled by grade](drafts/charts/entry_filled.png)
![Entry-level jobs posted](drafts/charts/entry_jobs_trend.png)

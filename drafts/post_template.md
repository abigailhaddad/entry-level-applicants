<!-- Template for the post. post_numbers.ipynb fills every placeholder in braces and writes entry_post_draft_vNN.md. Edit wording here; never type a number. -->

# Do Entry-Level Federal Jobs Get Applicants?

I wrote a lot of words last week about how the major limitation on the number of young people joining the government for professional jobs isn't lack of applicants, but that there just aren't many jobs they're eligible for—and that even when they are eligible, they're rarely selected by processes that rate them against older applicants with more experience.

I didn't share applicant counts there, but I do have them! They're not perfect, but they're enough to show:

- On average, entry-level jobs get more applications than mid-level jobs, and they end in a selection at least as often as more senior jobs.
- Applicant counts vary hugely, and what drives them is mostly the same at every grade: where the job is, then the agency and the occupation.
- The big national hiring efforts that look most like recruiting programs (many openings, lots of cities, GS-5 or GS-7) usually get a few hundred applications, and about a quarter get more than a thousand. That's roughly {big_apps_per_sel} applications per person selected.

What's happened to this kind of hiring since the inauguration? It's hard to say much about application counts for the big national efforts: there haven't been many, the mix of agencies is different, and we have counts for very few, because of gaps in the data and hiring that's still in progress. What's clear is that far fewer are being advertised.

As in the last two pieces ([No Front Door for New Grads](https://presentofcoding.substack.com/p/no-front-door-for-new-grads) and [Why the Government Doesn't 'Recruit' College Students](https://presentofcoding.substack.com/p/why-the-government-cant-recruit-like)), "entry level" means a professional or administrative job (the kind that hires college grads) starting at GS-5 or GS-7. For applications and selections, I'm only looking at jobs open to the public.

## Our three data sources

[GSA's hiring outcome data](https://catalog.data.gov/dataset/federal-hiring-assessments-and-selection-outcome-dataset) has application counts and whether anyone was selected for about three-quarters of public GS postings from {gsa_first} through {gsa_last}; most of the numbers here come from it. [OPM's hiring dashboard data](https://www.opm.gov/policy-data-oversight/federal-hiring-and-selection-outcome-dashboard/) runs through {opm_through} but covers far fewer jobs: about a quarter through fiscal 2024 and {opm_recent_cov}% since. [USAJOBS](https://huggingface.co/datasets/abigailhaddad/usajobs-scraping) has every posting and who can apply, but no application counts.

None of these show applicants' ages or qualifications. Whether someone was selected is a very rough stand-in for the second: if the hiring manager thinks no one is qualified, they're less likely to select anyone. Either way, "we get applicants, but they're mostly not qualified" is a different problem from "we're begging people to apply."

## How many people apply

Most government jobs don't get tons of applicants: the median public posting in the GSA data drew {all_median} applications, and fewer than 1 in 200 drew a thousand or more.

Entry-level postings drew more than mid-level ones: a median of {entry_median} against {mid_median} at GS-8 through 11. Each slab in this chart[^pave] holds a tenth of the postings at that grade, so you can see the whole range. The bottom tenth of entry-level postings got {entry_p10} or fewer applications; the top tenth got over a hundred.[^low]

![Applications per public posting by grade](charts/entry_spread.png)

What features of a job listing go with more applicants? The biggest is location. By "national," I mean a posting that's remote, lets you negotiate the location, or lists {nat_min_locs} or more locations.[^gsa] Entry-level national postings drew a median of {entry_nat_median} applications; a job in one rural place or small town drew {entry_rural_median}. Every grade falls off the same way:

![Median applications by location type and grade](charts/entry_where.png)

In every location type, entry-level jobs get more applicants than mid-level jobs. In some, they also get more than senior jobs (GS-14 and 15); in others, senior jobs get more.

Does the federal government struggle to get applicants into certain entry-level jobs? Absolutely, and we can start to see that here—but they're the same kinds of jobs it struggles to fill at mid and senior levels.

## The big national postings

Why single these out? They're the closest thing the government has (at least in this data) to the college recruiting programs big companies run, and they do a lot of the entry-level hiring. I mean national postings with "many" openings that top out at GS-9 or lower. There were {big_n} in the GSA data: {big_share_postings}% of entry-level public postings, but {big_share_sel}% of the people selected for entry-level jobs.[^many] All national entry-level postings together are {nat_share_postings}% of postings but about half of entry-level selections:

![Share of entry-level postings and selections, and median applications, by kind of posting](charts/entry_big.png)

Half of the big national postings drew at least {big_median} applications, and about a quarter drew more than a thousand. They hire a lot, too: three-quarters ended with someone selected, and nearly a third selected 10 or more people. The most common are CBP officers and other customs jobs ({big_customs} postings), natural resources and soil conservation jobs ({big_natres}), and Social Security claims specialists ({big_ssa}).

## What explains application counts

To further separate location from agency, occupation and grade, I ran a regression on every public professional and administrative posting at GS-5 and up, comparing postings at the same agency in the same year.[^reg] Each dot shows how many times more (or fewer) applications that kind of posting drew than a GS-8 through 11 administrative job in one metro area. The top dot, for entry level, sits at about ×{ent_mult}: an entry-level posting drew about {ent_mult} times as many applications as an otherwise similar GS-8 through 11 posting. The line through it shows the range the data are consistent with, ×{ent_mult_lo} to ×{ent_mult_hi}.

![Regression: what predicts applications per posting](charts/entry_regression.png)

As in the earlier chart, location matters most: a national posting draws about {nat_mult} times as many applications as the same job in one metro area. The agency comes next; grade matters much less.

Jobs that need a license or credential (mostly VA health jobs like clinical lab scientists and dietitians) also draw far fewer: a median of {lic_entry_median} applications at entry level. They're the only kind of job where entry level draws fewer than mid level. Jobs where OPM requires a specific degree draw fewer too.

## Entry-level jobs get a selection about as often as higher grades

So are hiring managers selecting people for these jobs, or deciding no one is qualified? Mostly selecting: about {entry_filled}% of entry-level public postings ended with someone selected, about the same as or a bit more than every grade from GS-8 up.[^twins] OPM's newer data shows the same through fiscal {opm_sel_through}. (A selection isn't quite a hire; the person might turn the job down.)

![Share of public postings that ended in a selection, by grade](charts/entry_filled.png)

## Since the inauguration

Since January 20, 2025, there have been far fewer big national entry-level postings: {after_big} through {hf_end}, about {after_per_month} a month, against {fy24_per_month} a month in fiscal 2024. More than a third are from one agency, the National Park Service, and only {after_with_counts} have application counts in OPM's data—too few, and too different a mix, to say much about interest.

What we can say is that agencies are posting far fewer entry-level jobs overall, open to the public or not. Counting a job posted both publicly and internally as one, entry-level jobs open to the public went from about {pub23} in fiscal 2023 to {pub25} in fiscal 2025 and {pub26} in fiscal 2026, which ended in September. Jobs open only to federal employees and other special groups went from about {int23} to {int25} and {int26}. Pathways jobs, open only to students and recent grads, fell the most: from about {pw23} in fiscal 2023 to about {pw25} in both fiscal 2025 and fiscal 2026. Almost all of these are for recent grads. Student internships mostly start below GS-5 or use student-trainee job series, so they aren't in these counts. Counting every grade and occupation, internships included, Pathways jobs went from about {pwall23} to {pwall26}.[^jobs]

![Entry-level jobs posted, by who can apply](charts/entry_jobs_trend.png)

## If you want a job

How hard is it to get hired by the federal government at entry level? There's no general answer; it varies too much by job. There's room for stories about qualified people who apply for job after job in their field and get turned down, and for stories about hiring managers who can't get more than a handful of applicants, none of them qualified.

Your odds are best in jobs that need a specific degree or credential, if you have it. Across all entry-level public postings there were about {all_aps} applications per person selected. For dietitians it was {aps_0630}; forestry {aps_0460}; civil engineering {aps_0810}; auditing {aps_0511}; electrical engineering {aps_0850}. Some open now:

- Air Force's PALACE Acquire intern program: [engineer]({url_palace_eng}), [computer engineer]({url_palace_ce}) and [chemist]({url_palace_chem}), open through {palace_close}
- Bureau of Reclamation [electrical engineer]({url_bor_ee}), {bor_grades}, Pacific Northwest, closes {bor_close}
- Pipeline and Hazardous Materials Safety Administration [general engineer (inspector)]({url_phmsa}), {phmsa_grades}
- VA [healthcare engineer]({url_va_hce}), West Haven, CT, {va_hce_grades}, closes {va_hce_close}
- {va_dietitians_open} VA dietitian postings, if you're a registered dietitian

These are mostly jobs where you can make more elsewhere. In fiscal 2023, GS-7 starting salaries for engineers, auditors and chemists, about ${pay_lo} to ${pay_hi}, were below what the lowest-paid tenth of those workers made nationally. HR and loan technician jobs, which draw far more applications per person selected, paid at or above that.[^pay]

## So is there an applicant-count problem for entry-level jobs, on top of a postings-count problem?

The government struggles to hire for certain types of jobs, but entry-level professional jobs, writ large, aren't one of them. They draw more applications than mid-level jobs and end in a selection at least as often. The postings that get few applicants are the same kinds at every grade: one place in a small town, or a credential the private sector pays more for.

Could the issue—what explains "we're begging young people to apply"—be that these applicant pools skew older, so that even with hundreds of applicants, few are young, and that's why young people aren't chosen very often? Sure, that could be happening, although it would surprise me if anyone were doing that analysis. But absent that, we're back where we started last week: not attracting enough applicants isn't why the government hires so few young people.

[^pave]: These are called [pavement plots](https://planspace.org/20260908-pavement_plots/).

[^low]: GS-1 through 4 is left out of the grade charts and the regression because few professional or administrative jobs start there.

[^gsa]: GSA/OPM Federal Hiring Assessments and Selection Outcome Dataset (data.gov): public (delegated examining) GS postings in USA Staffing, {gsa_first} through {gsa_last}, {gsa_pa_postings} professional and administrative postings. Location from the posting's listed places, matched to Census places and OMB's 2023 metro areas. Licensing and degree groups from OPM's qualification standards.

[^many]: "Many" is the number of openings the posting listed on USAJOBS. {blank_pct}% of entry-level postings left that field blank, including {blank_cand} national ones that top out at GS-9 or lower, so we may be missing out on some additional postings.

[^reg]: {reg_n} postings. Poisson regression with agency (bureau) and fiscal-year fixed effects, also holding fixed whether OPM requires a license or degree, professional vs administrative, permanent vs term, days open and application caps. Entry level: +{ent_ppml}% (95% CI +{ent_ppml_lo}% to +{ent_ppml_hi}%) against GS-8 through 11; +{ent_ols}% on log(1 + applications), which gives the biggest postings less weight.

[^twins]: Agencies often post one job twice at once, for the public and for current federal employees, and select from only one. Counted separately, a job filled from the internal posting looks like a public posting that failed. So a job counts as filled if anyone was selected off either posting: in the GSA data, using its flag for a selection made through a linked announcement; in OPM's data, by matching postings with the same agency, occupation, grade, title, and open and close dates. Applications per selection use only the public posting.

[^pay]: Federal pay: the median minimum salary posted on USAJOBS for public GS-7 postings opened in fiscal 2023 in each occupation, including locality pay and special rates. Outside pay: BLS Occupational Employment and Wage Statistics, May 2023, national 10th percentile: [civil engineers]({bls_0810}), [electrical engineers]({bls_0850}), [accountants and auditors]({bls_0511}), [chemists]({bls_1320}), [HR specialists]({bls_0201}), [loan interviewers and clerks]({bls_1101}). BLS covers workers at every experience level, and the occupation matches are approximate.

[^jobs]: USAJOBS postings by fiscal year opened, through {hf_end}. Postings with the same agency, title, occupation, grades, open and close dates and locations count as one job, open to the public if any of them is. Entry level here: GS, lowest grade GS-5 to 7, in a professional or administrative series. These are jobs posted, not people hired: [No Front Door for New Grads](https://presentofcoding.substack.com/p/no-front-door-for-new-grads) counted Pathways hires, which include interns at every grade.

"""Shared data loading for post_numbers.ipynb. Everything the post says is computed in the notebook; this file only
reads and tags the data.

GSA's Federal Hiring Assessments and Selection Outcome Dataset (cache/gsa.parquet, from gsa_pull.py): USA Staffing
rows, GS pay plan, postings open to the public (Vacancy_Announcement_Types has DE). Applications are applications,
not people. Tags per posting:
  level    lowest grade on the posting (grade 00 ignored): 1-4, 5-7, 8-11, 12-13, 14-15
  patco    OPM occupational category of the series (EHRI, Sept 2024), the series' most common one
  where    remote / negotiable / overseas / multi / one place: metro, micro, rural (OMB 2023), unmatched
  national remote, negotiable, or NATIONAL_MIN_LOCS+ locations
  loc      national / several places / one metro place / one rural/small-town place / one place, other
Place matching: 'City, ST' to Census 2020 places, then county to OMB's 2023 metro/micro list. Military bases that
aren't Census places are placed by county (BASES).
"""
import json
import re
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

HERE = Path(__file__).parent
C = HERE / "cache"            # downloads (git-ignored); fetch() fills it
DATA = HERE / "data"          # small lookup tables, committed
GSA = C / "gsa.parquet"       # from gsa_pull.py
GEO = C / "geo"
OPM = C / "opm_usas_source_2026-10-01.parquet"
PATCO = DATA / "patco_by_series.csv"       # each series' most common OPM category in EHRI, September 2024
TIERS = DATA / "opm_series_tiers.json"     # from github.com/abigailhaddad/opm-educ-req (OPM qualification standards)
HF_REPO = "abigailhaddad/usajobs-scraping"
HF_REVISION = "0a1a07e17e7d4fed75317cb41bf63c1b1654df82"   # USAJOBS monthly files as of 2026-12-13
# Downloads, each checked against the SHA-256 of the copy the post's numbers were computed from.
SOURCES = {
    GEO / "national_place_by_county2020.txt": (
        "https://www2.census.gov/geo/docs/reference/codes2020/national_place_by_county2020.txt",
        "9996494d33cf6ee4527491508aa1b8dae85dcff3a979886e19b0b375e5d06ec6"),
    GEO / "list1_2023.xlsx": (
        "https://www2.census.gov/programs-surveys/metro-micro/geographies/reference-files/2023/delineation-files/list1_2023.xlsx",
        "952c4b1e78acbb54e6ec9412434b7602fedacbf021736351a63c181bdb753629"),
    OPM: ("hf://abigailhaddad/opm-hiring-dashboard@768e4da62139ace19c94efa95359d772fa9075e2/data/usas_source.parquet",
          "b5b139a256f55f8c9eebb8a30d351c7d20956c7db46cfb48344f0c607474c1e9"),
}
LEVELS = ["1-4", "5-7", "8-11", "12-13", "14-15"]
NATIONAL_MIN_LOCS = 5
DAYBINS = [-1, 5, 9, 14, 29, 10_000]   # same-day postings (0 days) go in <=5
DAYLAB = ["<=5", "6-9", "10-14", "15-29", "30+"]
STATES = set("AL AK AZ AR CA CO CT DE DC FL GA HI ID IL IN IA KS KY LA ME MD MA MI MN MS MO MT NE NV NH NJ NM NY NC "
             "ND OH OK OR PA RI SC SD TN TX UT VT VA WA WV WI WY PR GU VI AS MP".split())


def say(s=""):
    print(s)


def fetch():
    """Download the Census, OMB and OPM files if they're missing, and check each one's SHA-256."""
    import hashlib
    import shutil
    import urllib.request
    for path, (url, sha) in SOURCES.items():
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            if url.startswith("hf://"):
                from huggingface_hub import hf_hub_download
                repo, rest = url[5:].split("@")
                rev, fname = rest.split("/", 1)
                shutil.copy(hf_hub_download(repo, fname, repo_type="dataset", revision=rev), path)
            else:
                req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                path.write_bytes(urllib.request.urlopen(req).read())
        got = hashlib.sha256(path.read_bytes()).hexdigest()
        assert got == sha, f"{path.name}: SHA-256 {got} is not the expected {sha}"
    assert GSA.exists(), "run gsa_pull.py first"


# Military installations are not Census places. The largest ones in the data, by the county they sit in
# (class then comes from OMB's file like everything else).
BASES = {
    ("TX", "fort sam houston"): "Bexar County", ("NC", "fort bragg"): "Cumberland County",
    ("NC", "fort liberty"): "Cumberland County", ("IL", "hines"): "Cook County",
    ("TN", "fort campbell"): "Montgomery County", ("KY", "fort campbell"): "Christian County",
    ("HI", "tripler army medical center"): "Honolulu County", ("CA", "camp pendleton"): "San Diego County",
    ("AK", "fort wainwright"): "Fairbanks North Star Borough", ("NC", "camp lejeune"): "Onslow County",
    ("GA", "fort gordon"): "Richmond County", ("GA", "fort eisenhower"): "Richmond County",
    ("PA", "indiantown gap"): "Lebanon County", ("OK", "fort sill"): "Comanche County",
    ("WI", "fort mccoy"): "Monroe County", ("CA", "mather afb"): "Sacramento County",
    ("WA", "joint base lewis-mcchord"): "Pierce County", ("KS", "fort leavenworth"): "Leavenworth County",
    ("AZ", "fort huachuca"): "Cochise County", ("SC", "fort jackson"): "Richland County",
    ("MT", "fort harrison"): "Lewis and Clark County", ("TX", "fort hood"): "Bell County",
    ("TX", "fort cavazos"): "Bell County", ("TX", "fort bliss"): "El Paso County",
    ("KY", "fort knox"): "Hardin County", ("MO", "fort leonard wood"): "Pulaski County",
    ("GA", "fort benning"): "Muscogee County", ("GA", "fort moore"): "Muscogee County",
    ("GA", "fort stewart"): "Liberty County", ("KS", "fort riley"): "Geary County",
    ("NY", "fort drum"): "Jefferson County", ("CO", "fort carson"): "El Paso County",
    ("AL", "fort rucker"): "Dale County", ("AL", "fort novosel"): "Dale County",
    ("LA", "fort polk"): "Vernon Parish", ("LA", "fort johnson"): "Vernon Parish",
    ("VA", "fort lee"): "Prince George County", ("VA", "fort gregg-adams"): "Prince George County",
    ("NJ", "picatinny arsenal"): "Morris County", ("AL", "redstone arsenal"): "Madison County",
    ("MD", "aberdeen proving ground"): "Harford County", ("MD", "fort meade"): "Anne Arundel County",
    ("MD", "fort george g meade"): "Anne Arundel County", ("TX", "fort worth"): "Tarrant County",
    ("OH", "wright-patterson afb"): "Greene County", ("UT", "hill afb"): "Davis County",
    ("OK", "tinker afb"): "Oklahoma County", ("GA", "robins afb"): "Houston County",
    ("NM", "white sands missile range"): "Doña Ana County", ("UT", "dugway"): "Tooele County",
    ("AZ", "yuma proving ground"): "Yuma County", ("CA", "edwards afb"): "Kern County",
}
TERRITORIES = {"GU", "VI", "AS", "MP"}
CT_OLD = {"001": "metropolitan", "003": "metropolitan", "005": "micropolitan", "007": "metropolitan",
          "009": "metropolitan", "011": "metropolitan", "013": "metropolitan", "015": "micropolitan"}


def norm(s: str) -> str:
    s = s.lower().replace(".", "").replace("'", "").replace("-", " ")
    s = re.sub(r"^saint\b", "st", s)
    s = re.sub(r"^fort\b", "ft", s)
    return re.sub(r"\s+", " ", s).strip()


SUFFIX = re.compile(r"\s+(city and borough|consolidated government.*|metropolitan government.*|unified government.*|"
                    r"urban county|city|town|village|borough|cdp|municipality|comunidad|zona urbana)(\s*\(balance\))?$",
                    re.I)


def place_lookup() -> dict:
    pc = pd.read_csv(GEO / "national_place_by_county2020.txt", sep="|", dtype=str)
    pc["fips"] = pc.STATEFP + pc.COUNTYFP
    pc["name"] = pc.PLACENAME.str.replace(SUFFIX, "", regex=True).map(norm)
    d = pd.read_excel(GEO / "list1_2023.xlsx", header=2, dtype=str)
    d = d[d["FIPS State Code"].notna()]
    d["fips"] = d["FIPS State Code"].str.zfill(2) + d["FIPS County Code"].str.zfill(3)
    kind = dict(zip(d.fips, d["Metropolitan/Micropolitan Statistical Area"].str.split().str[0].str.lower()))
    pc["cls"] = pc.fips.map(kind).fillna("rural")
    # Connecticut: OMB 2023 uses planning regions, the 2020 place file uses the old counties
    ct = pc.STATE.eq("CT")
    pc.loc[ct, "cls"] = pc.loc[ct, "COUNTYFP"].map(CT_OLD)
    # a place in several counties: metro wins over micro over rural
    rank = {"metropolitan": 0, "micropolitan": 1, "rural": 2}
    pc["r"] = pc.cls.map(rank)
    # consolidated names ("Nashville-Davidson", "Lexington-Fayette", "Boise City"): also key the short name
    raw = pc.PLACENAME.str.replace(SUFFIX, "", regex=True)
    alias = pc.assign(name=raw.str.split("-").str[0].map(norm))
    alias = pd.concat([alias, pc[raw.eq("Boise City")].assign(name="boise")])
    allp = pd.concat([pc, alias]).sort_values("r")
    best = allp.drop_duplicates(["STATE", "name"])
    lab = {"metropolitan": "metro", "micropolitan": "micro", "rural": "rural"}
    look = {(s, n): lab[c] for s, n, c in zip(best.STATE, best.name, best.cls)}
    # county names used as the city ("Montgomery County, MD"), and the hand-placed bases
    cty = pc.drop_duplicates(["STATE", "COUNTYNAME"])
    cl = {(s, norm(c)): lab[k] for s, c, k in zip(cty.STATE, cty.COUNTYNAME, cty.cls)}
    look.update({k: v for k, v in cl.items() if k not in look})
    for (s, b), c in BASES.items():
        look[(s, norm(b))] = cl[(s, norm(c))]
    return look


def where(locs: str, look: dict):
    if not isinstance(locs, str) or not locs.strip():
        return "none", 0
    parts = [p.strip() for p in locs.split("|") if p.strip()]
    n = len(parts)
    if re.search(r"remote|anywhere in the u", locs, re.I):
        return "remote", n
    if re.search(r"negotiable|nationwide|various|multiple locations", locs, re.I):
        return "negotiable", n
    us = []
    for p in parts:
        bits = [b.strip() for b in p.split(",")]
        st = bits[1] if len(bits) > 1 else ""
        if st.upper() not in STATES:
            return "overseas", n
        us.append((st.upper(), bits[0]))
    if n > 1:
        return "multi", n
    st, city = us[0]
    if st in TERRITORIES:
        return "territory", 1
    return look.get((st, norm(city)), "unmatched"), 1


def load() -> pd.DataFrame:
    """Tag every public GS posting in the GSA data; returns (postings, drop counts)."""
    con = duckdb.connect()
    pat = patco_table()
    mixed = pat[pat.n_categories > 1]
    say(f"PATCO by series: {len(pat)} series; {len(mixed)} mix categories (assigned their most common; the "
        f"smallest top share is {mixed.top_share.min():.0%}). Professional is never mixed: "
        f"{'yes' if not mixed.cat.eq('P').any() else 'NO'}.")
    patco = dict(zip(pat.series, pat.cat))
    g = con.sql(f"""SELECT USAJOBS_Control_Number cn, Agency agency, Bureau bureau, ltrim(Grade, chr(39)) grade,
                    lpad(ltrim(Job_Series_Number, chr(39)), 4, '0') series, Job_Series_Title stitle, Vacancy_Job_Title title,
                    Announcement_Locations locs, Announcement_Open_Date_FY fy,
                    TRY_CAST(Announcement_Close_Date AS INT) - TRY_CAST(Announcement_Open_Date AS INT) AS days,
                    "Application_Limit_Set?" = 'Yes' capped, TRY_CAST(Application_Limit AS INT) cap,
                    TRY_CAST(Total_Applications AS INT) apps,
                    TRY_CAST(Number_of_Selections_Made_off_this_Job_Announcement AS INT) nsel,
                    Selection_Made_off_this_Job_Announcement = 'Yes' sel,
                    Vacancy_Eligibility_List elig, Appointing_Authority_List auth
                    FROM '{GSA}' WHERE Source = 'USA_Staffing' AND Pay_Plan = 'GS'
                    AND contains(Vacancy_Announcement_Types, 'DE')""").df()
    n0 = len(g)
    gl = g.grade.str.split("/").map(lambda xs: [int(x) for x in xs if x.isdigit() and int(x) > 0])
    g["glo"] = gl.map(lambda xs: min(xs) if xs else np.nan)
    g["level"] = pd.cut(g.glo, [0, 4, 7, 11, 13, 15], labels=LEVELS).astype(str)
    g["patco"] = g.series.map(patco).fillna("?")
    look = place_lookup()
    w = g.locs.map(lambda s: where(s, look))
    g["where"], g["nloc"] = w.str[0], w.str[1]
    g["national"] = g["where"].isin(["remote", "negotiable"]) | (g.nloc >= NATIONAL_MIN_LOCS)
    g["daybin"] = pd.cut(g.days, DAYBINS, labels=DAYLAB).astype(str)
    g["health"] = g.series.str.startswith("06")
    g["loc"] = np.select([g.national, g.nloc > 1, g["where"].isin(["rural", "micro"]), g["where"].eq("metro")],
                         ["national", "several places", "one rural/small-town place", "one metro place"], "one place, other")
    g["pathways"] = (g.elig.fillna("") + g.auth.fillna("")).str.contains("pathway", case=False)
    drop = {"grade 00 only": g.glo.isna(), "no application count": g.apps.isna(), "no open/close date": g.days.isna(),
            "series has no PATCO (not in EHRI)": g.patco.eq("?")}
    keep = ~np.logical_or.reduce(list(drop.values()))
    return g[keep].copy(), {"public GS postings": n0, **{k: int(v.sum()) for k, v in drop.items()}}


def patco_table():
    """Each series' most common OPM category (EHRI, September 2024; ties, only 1107, went to T)."""
    return pd.read_csv(PATCO, dtype={"series": str}).rename(columns={"category": "cat"})


def patco_map():
    p = patco_table()
    return dict(zip(p.series, p.cat))


def tiers():
    """OPM education tier of each series (opm-educ-req): degree required, licensed profession, degree optional."""
    t = {r["series_num"].zfill(4): r["tier"] + (":" + r["mandatory_type"] if r.get("mandatory_type") else "")
         for r in json.load(open(TIERS))}
    lab = {"mandatory:qualification": "degree required", "mandatory:professional": "licensed profession",
           "optional": "degree optional"}
    return {k: lab.get(v, "other") for k, v in t.items()}


def usajobs(first, last):
    """USAJOBS postings from the monthly Hugging Face files, (year, month) to (year, month): one row per control number."""
    fl = ", ".join(f"'{f}'" for f in hf_files(months(first, last)))
    return duckdb.connect().sql(f"""SELECT CAST(usajobsControlNumber AS VARCHAR) cn, min(totalOpenings) openings,
          min(positionLocations) locs, min(hiringPaths) paths, min(jobCategories) cats,
          min(payScale) pay, min(minimumGrade) g1, min(maximumGrade) g2,
          min(TRY_CAST(positionOpenDate AS DATE)) od, min(positionTitle) title,
          min(hiringAgencyName) agency, min(hiringDepartmentName) dept
        FROM read_parquet([{fl}], union_by_name=true) GROUP BY 1""").df()


def openings_kind(o):
    o = str(o).strip().lower()
    if o in ("few", "many"):
        return o
    if o.isdigit():
        return "1" if int(o) <= 1 else ("2-9" if int(o) <= 9 else "10+")
    return "unknown"


def national_locs(locs):
    """USAJOBS location list (JSON): remote, negotiable, nationwide, or NATIONAL_MIN_LOCS+ places."""
    try:
        xs = json.loads(locs)
    except Exception:
        return False
    txt = " ".join(str(x.get("positionLocationCity", "")) for x in xs)
    return bool(re.search(r"remote|anywhere in the u|negotiable|nationwide|various|multiple locations", txt, re.I)) \
        or len(xs) >= NATIONAL_MIN_LOCS


def top_grade(grade):
    """Highest grade in GSA's 'a/b/c' grade field."""
    return max([int(v) for v in str(grade or "").split("/") if v.strip().isdigit()] or [0])


def hf_files(months):
    """Local paths of the monthly USAJOBS files on Hugging Face at HF_REVISION (downloaded once, then cached)."""
    from huggingface_hub import hf_hub_download
    return [hf_hub_download(HF_REPO, f"data/{m}.parquet", repo_type="dataset", revision=HF_REVISION) for m in months]


def months(first, last):
    """'YYYY_MM' strings from first to last, inclusive, each given as (year, month)."""
    out, (y, m) = [], first
    while (y, m) <= last:
        out.append(f"{y}_{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out

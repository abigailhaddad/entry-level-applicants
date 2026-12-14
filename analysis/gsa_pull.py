"""GSA's Federal Hiring Assessments and Selection Outcome Dataset (data.gov; FY2020 through Dec 31, 2023) to
parquet. The three xlsx files are read with the standard library (no Excel package installed here).

    python gsa_pull.py       # downloads to cache/gsa_xlsx/, writes cache/gsa.parquet

Every column is kept as text. Excel serial dates are left as they are (days since 1899-12-30).
"""
import re
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pandas as pd

BASE = "https://inventory.data.gov/dataset/4189591b-d78e-4ad3-9d75-582175ad0b3f/resource"
FILES = [
    f"{BASE}/ef9d8bb1-2b4f-4618-98d1-bf96deaa6503/download/hiring_selections_and_outcomes_public_data_set_as_of_dec_31_2023_fy2020_fy2021.xlsx",
    f"{BASE}/dc0a8624-0f45-4d39-97d7-2a6694810d19/download/hiring_selections_and_outcomes_public_data_set_as_of_dec_31_2023_fy2022_fy2023.xlsx",
    f"{BASE}/6de5e82a-3e16-491c-baf9-204c3b2f4767/download/hiring_selections_and_outcomes_public_data_set_as_of_dec_31_2023_fy2024.xlsx",
]
EXPECTED_ROWS = 1161779          # rows in the three files as published (checked after the pull)
C = Path(__file__).parent / "cache"
NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def col(ref):
    n = 0
    for ch in re.match(r"[A-Z]+", ref).group(0):
        n = n * 26 + ord(ch) - 64
    return n - 1


def read(path):
    z = zipfile.ZipFile(path)
    sheets = [n for n in z.namelist() if n.startswith("xl/worksheets/sheet")]
    if len(sheets) != 1:
        raise SystemExit(f"{path.name}: expected one sheet, found {sheets}")
    ss = []
    for _, el in ET.iterparse(z.open("xl/sharedStrings.xml")):
        if el.tag == NS + "si":
            ss.append("".join(t.text or "" for t in el.iter(NS + "t"))); el.clear()
    hdr, rows = None, []
    for _, el in ET.iterparse(z.open(sheets[0])):
        if el.tag == NS + "row":
            r = {}
            for c in el.iter(NS + "c"):
                v, i = c.find(NS + "v"), col(c.get("r"))
                if c.get("t") == "s" and v is not None:
                    r[i] = ss[int(v.text)]
                elif c.get("t") == "inlineStr":
                    r[i] = "".join(t.text or "" for t in c.iter(NS + "t"))
                else:
                    r[i] = v.text if v is not None else None
            if hdr is None:
                hdr = [r.get(i) for i in range(max(r) + 1)]
            else:
                rows.append([r.get(i) for i in range(len(hdr))])
            el.clear()
    return pd.DataFrame(rows, columns=hdr, dtype="string")


def main():
    d = C / "gsa_xlsx"
    d.mkdir(exist_ok=True)
    parts = []
    for u in FILES:
        p = d / u.rsplit("/", 1)[1]
        if not p.exists():
            print("downloading", p.name); urllib.request.urlretrieve(u, p)
        x = read(p); x["file"] = p.name; parts.append(x); print(p.name, len(x))
    df = pd.concat(parts, ignore_index=True)
    print("rows", len(df), "expected", EXPECTED_ROWS)
    if len(df) != EXPECTED_ROWS:
        raise SystemExit("row count differs from the notebook's; not writing")
    df.to_parquet(C / "gsa.parquet")


if __name__ == "__main__":
    main()

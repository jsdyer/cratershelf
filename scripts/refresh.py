"""Extract the Canadian impact structures in Table 1 of Schmieder & Kring (2020)."""

import argparse
import hashlib
import json
import re
import unicodedata
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://www.ebi.ac.uk/europepmc/webservices/rest/PMC6987741/fullTextXML"


def slug(name):
    plain = (
        unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    )
    return re.sub(r"[^a-z0-9]+", "-", plain).strip("-")


def coordinate(label):
    match = re.fullmatch(r"(\d+)°(\d+)′([NSEW])", label)
    if not match:
        raise ValueError(f"Unknown table coordinate {label!r}")
    degrees, minutes, direction = match.groups()
    return round(
        (int(degrees) + int(minutes) / 60) * (-1 if direction in "SW" else 1), 6
    )


def extract(raw):
    article = ET.fromstring(raw)
    table = article.find(".//table-wrap[@id='tb1']/table")
    fields = [
        " ".join("".join(cell.itertext()).split()) for cell in table.find("thead/tr")
    ]
    if (
        fields[1:6]
        != ["Impact structure", "Country", "Latitude", "Longitude", "Diameter (km)"]
        or fields[11] != "Recommended age (Ma)"
    ):
        raise ValueError("The published table headings changed")
    rows = []
    for row in table.find("tbody"):
        cells = [" ".join("".join(cell.itertext()).split()) for cell in row]
        if cells[2] != "Canada":
            continue
        if len(cells) != len(fields):
            raise ValueError(f"Incomplete row {cells[0]}")
        rows.append(
            dict(
                id=slug(cells[1]),
                number=int(cells[0]),
                name=cells[1],
                latitude=coordinate(cells[3]),
                longitude=coordinate(cells[4]),
                latitude_label=cells[3],
                longitude_label=cells[4],
                diameter=float(cells[5]),
                rock=cells[6],
                impactor=cells[7],
                strata=cells[8],
                isotope=cells[9],
                other=cells[10],
                age=cells[11],
                reference=cells[12],
            )
        )
    if (
        len(rows) != 31
        or len({r["id"] for r in rows}) != len(rows)
        or any(not r["age"] or not r["reference"] for r in rows)
    ):
        raise ValueError("The 2019 Canadian edition is incomplete")
    return {
        "edition": "September 2019",
        "doi": "10.1089/ast.2019.2085",
        "table": 1,
        "source_sha256": hashlib.sha256(raw).hexdigest(),
        "records": sorted(rows, key=lambda r: r["name"]),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--xml", type=Path, help="Use a previously downloaded full-text JATS XML file"
    )
    args = parser.parse_args()
    if args.xml:
        raw = args.xml.read_bytes()
    else:
        with urlopen(
            Request(
                SOURCE,
                headers={
                    "User-Agent": "CoolCode crater research (https://coolcode.ca/)"
                },
            ),
            timeout=60,
        ) as response:
            raw = response.read()
    data = extract(raw)
    target = ROOT / "web/data/catalogue.json"
    temporary = target.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    temporary.replace(target)
    print(f"Saved {len(data['records'])} structures from Table 1.")

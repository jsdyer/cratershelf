"""Generate site profiles without rounding away the source's geological uncertainty."""

from html import escape
from diameters import fragment
from urllib.parse import urlencode
from math import asin, cos, radians, sin, sqrt

ARTICLE = "https://doi.org/10.1089/ast.2019.2085"


def esc(value):
    return escape(str(value), quote=True)


def distance(a, b):
    lat1, lat2 = radians(a["latitude"]), radians(b["latitude"])
    dl = radians(b["longitude"] - a["longitude"])
    return 12742 * asin(
        min(
            1,
            sqrt(
                sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dl / 2) ** 2
            ),
        )
    )


def age(record):
    text = record["age"]
    return text if text.endswith("Ma") else text + " Ma"


def links(pages, prefix):
    return (
        '<div class="cards">'
        + "".join(
            f'<a href="{prefix}{p["slug"]}/">{esc(p["name"])}<small>{esc(p["summary"])}</small></a>'
            for p in pages
        )
        + "</div>"
    )


def homepage(snapshot, config, pages):
    by_id = {p["slug"]: p for p in pages}
    options = "".join(
        f'<option value="{i}">{esc(city[0])}</option>'
        for i, city in enumerate(config["locations"])
    )
    rocks = sorted({r["rock"] for r in snapshot["records"]})
    rows = sorted(snapshot["records"], key=lambda r: -r["diameter"])[:5]
    start = "".join(
        f'<tr><td><a href="results/{r["id"]}/">{esc(r["name"])}</a></td><td>{r["diameter"]:g}</td><td>{esc(age(r))}</td><td>{esc(r["rock"])}</td><td>—</td></tr>'
        for r in rows
    )
    return f"""<h2 id="catalogue">Find a structure</h2><p class="context">Table 1 · {esc(snapshot['edition'])} compilation · {len(pages)} Canadian structures. Ages are millions of years before present (Ma).</p>
<form id="search"><label>Name or reference<input id="q" type="search" placeholder="Try Montagnais"></label>
<label>Target rock<select id="rock"><option value="">All rock types</option>{''.join('<option>'+esc(x)+'</option>' for x in rocks)}</select></label>
<label>Sort by<select id="sort"><option value="size">Largest diameter</option><option value="name">Name</option><option value="distance">Nearest to coordinates</option></select></label>
<label>Nearby starting point<select id="place"><option value="">Enter coordinates</option>{options}</select></label>
<label>Latitude<input id="latitude" type="number" step="any" min="-90" max="90" inputmode="decimal"></label>
<label>Longitude<input id="longitude" type="number" step="any" min="-180" max="180" inputmode="decimal"></label><button type="submit">Find structures</button><button id="reset-search" type="button">Reset</button></form>
<p id="status" role="status">Five largest listed structures.</p><div class="scroll"><table><thead><tr><th>Structure</th><th>Diameter (km)</th><th>Recommended age</th><th>Target rock</th><th>Distance (km)</th></tr></thead><tbody id="matches">{start}</tbody></table></div>
<p class="context">Distances use the published structure centres. Coordinates and searches stay in this browser. The publication includes eroded and buried structures.</p>
<section><h2>Explore a structure</h2>{links([by_id[i] for i in config['featured']], 'results/')}<p><a href="results/">Browse all {len(pages)} profiles</a></p></section>"""


def directory(pages):
    return '<p><a href="../compare/">Compare diameters to scale</a></p>' + links(pages, "./") + '<p><a href="../">Search and compare structures</a></p>'


def make_pages(snapshot, config):
    records = snapshot["records"]
    for r in records:
        label = r["name"]
        summary = f'{r["diameter"]:g} km in diameter · {age(r)}'
        intro = f'{label} has a listed diameter of {r["diameter"]:g} km. The September 2019 compilation gives its recommended impact age as {age(r)}.'
        fields = [
            ("Diameter", f'{r["diameter"]:g} km'),
            ("Recommended age", age(r)),
            ("Target rock", r["rock"]),
            ("Table coordinates", r["latitude_label"] + " " + r["longitude_label"]),
            ("Reported impactor", r["impactor"]),
            ("Stratigraphic evidence", r["strata"]),
            ("Radioisotopic evidence", r["isotope"]),
            ("Other evidence", r["other"]),
            ("Age reference in Table 1", r["reference"]),
        ]
        details = "".join(f"<dt>{esc(k)}</dt><dd>{esc(v)}</dd>" for k, v in fields if v)
        nearby = sorted(
            (distance(r, s), s["id"], s["name"]) for s in records if s["id"] != r["id"]
        )[:3]
        near = "".join(
            f'<li><a href="../{i}/">{esc(n)}</a> · approximately {d:,.0f} km</li>'
            for d, i, n in nearby
        )
        map_url = (
            "https://www.openstreetmap.org/?"
            + urlencode({"mlat": r["latitude"], "mlon": r["longitude"]})
            + "#map=8/"
            + str(r["latitude"])
            + "/"
            + str(r["longitude"])
        )
        other = next(i for i in config["comparisons"][0][1:] if i != r["id"])
        body = f"""<p><a href="../../compare/{fragment(r['id'], other)}">See {esc(label)} to scale beside another structure</a></p><section class="panel"><h2>Published measurements</h2><dl>{details}</dl><p><a href="{esc(map_url)}">View the published coordinates on OpenStreetMap</a></p></section>
<section><h2>Nearby structures in this compilation</h2><ul>{near}</ul><p>Distances are straight-line centre-to-centre estimates. The authors report impact ages in millions of years (Ma). Limits, ranges and question marks retain their published meaning.</p></section>
<p><a href="../../?{esc(urlencode({'q':label}))}#catalogue">Open {esc(label)} in the search</a></p>"""
        yield dict(
            slug=r["id"],
            name=label,
            summary=summary,
            title=label + " impact structure",
            description=intro,
            html=body,
        )


def schema(snapshot, base):
    return [
        {
            "@id": base + "#dataset",
            "@type": "Dataset",
            "name": "Canadian impact structures from Schmieder and Kring",
            "description": f'The {len(snapshot["records"])} Canadian entries in Table 1 of the September 2019 impact-structure compilation.',
            "creator": [
                {"@type": "Person", "name": "Martin Schmieder"},
                {"@type": "Person", "name": "David A. Kring"},
            ],
            "license": "https://creativecommons.org/licenses/by/4.0/",
            "isBasedOn": ARTICLE,
            "url": base,
            "version": snapshot["edition"],
            "distribution": {
                "@type": "DataDownload",
                "encodingFormat": "application/json",
                "contentUrl": base + "data/catalogue.json",
            },
        }
    ]

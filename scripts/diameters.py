"""Build a usable first comparison and the complete linear diameter ranking."""

from html import escape
from math import isfinite
from urllib.parse import urlencode

TABLE = "https://pmc.ncbi.nlm.nih.gov/articles/PMC6987741/#tb1"


def width(km):
    return f"{km * 1000:g} m" if km < 1 else f"{km:g} km"


def fragment(a, b):
    return "#" + escape(urlencode(dict(a=a, b=b)))


def options(rows, selected):
    return "".join(
        f'<option value="{escape(r["id"])}" data-name="{escape(r["name"])}" '
        f'data-number="{r["number"]}" data-width="{width(r["diameter"])}" data-km="{r["diameter"]}"'
        f'{" selected" if r["id"] == selected else ""}>'
        f'{escape(r["name"])} · {width(r["diameter"])}</option>'
        for r in rows
    )


def disc(row, side, maximum, prefix):
    ratio = row["diameter"] / maximum
    name = escape(row["name"])
    return f"""<div class="specimen {side}">
<a id="profile-{side}" href="{prefix}results/{escape(row['id'])}/">
<svg aria-hidden="true" viewBox="0 0 224 218">
<defs><radialGradient id="shade-{side}" cx=".5" cy=".5" r=".5">
<stop stop-color="currentColor" stop-opacity=".42"/>
<stop offset=".63" stop-color="currentColor" stop-opacity=".63"/>
<stop offset=".87" stop-color="currentColor"/>
<stop offset=".94" stop-color="currentColor" stop-opacity=".58"/>
<stop offset=".99" stop-color="currentColor"/>
</radialGradient></defs>
<g transform="translate(112 109)"><g id="shape-{side}" transform="scale({ratio})">
<circle r="100" fill="url(#shade-{side})"/>
<g fill="none" stroke="white"><circle r="93"/><circle r="84" opacity=".6"/>
<path d="M-99 0H99 M-99 -5V5 M99 -5V5" stroke-width="1.6"/></g>
</g><path id="marker-{side}" d="M-16 0h10 M6 0h10 M0 -16v10 M0 6v10" stroke="currentColor" stroke-width="1.3" visibility="{'visible' if ratio < .04 else 'hidden'}"/></g>
</svg>
<strong id="width-{side}">{width(row['diameter'])}</strong>
<span id="name-{side}">{name}</span></a>
<small><a href="{TABLE}" id="row-{side}">Table 1, row {row['number']}</a></small>
</div>"""


def ranking(rows):
    maximum = rows[0]["diameter"]
    items = "".join(
        f'<li><a href="../results/{escape(r["id"])}/">{escape(r["name"])}</a>'
        f'<span class="track" aria-hidden="true"><i style="width:{100*r["diameter"]/maximum}%"></i></span>'
        f'<strong>{width(r["diameter"])}</strong>'
        f'<button type="button" hidden data-against="{escape(r["id"])}">Compare</button></li>'
        for r in rows
    )
    return f"""<section id="ranking" tabindex="-1"><h2>All {len(rows)} diameters, largest first</h2>
<p>Each bar starts at zero. The full width is {width(maximum)}. The smallest structures can be narrower than one screen pixel. Open a name for the published measurements.</p>
<p id="against" hidden></p><ol class="ranking">{items}</ol></section>"""


def comparison(snapshot, config, full=False):
    rows = sorted(snapshot["records"], key=lambda r: (-r["diameter"], r["name"]))
    if not all(isfinite(r["diameter"]) and r["diameter"] > 0 for r in rows):
        raise ValueError("Expected positive finite diameters")
    by_id = {r["id"]: r for r in rows}
    presets = config["comparisons"]
    if not presets or any(x not in by_id or y not in by_id or x == y for _, x, y in presets):
        raise ValueError("Each preset needs two distinct catalogue IDs")
    _, x, y = presets[0]
    a, b = by_id[x], by_id[y]
    big, small = sorted((a, b), key=lambda r: -r["diameter"])
    maximum = big["diameter"]
    ratio = maximum / small["diameter"]
    prefix = "../" if full else "./"
    target = "" if full else "compare/"
    distances = config["distances"]
    if not distances or not all(isfinite(km) and km > 0 for _, km in distances):
        raise ValueError("Expected positive comparison distances")
    units = "".join(f'<option value="{km}">{escape(label)}</option>' for label, km in distances)
    buttons = "".join(
        f'<button type="button" data-a="{escape(i)}" data-b="{escape(j)}">{escape(label)}</button>'
        for label, i, j in presets
    )
    message = (
        f'{escape(big["name"])} is about {ratio:,.4g} times as wide as {escape(small["name"])}. '
        f'Its circle covers about {ratio**2:,.4g} times the area.'
        if ratio != 1 else "Both have the same listed diameter and circular area."
    )
    if ratio == 2:
        message = f'{escape(big["name"])} is twice as wide as {escape(small["name"])}. Its circle covers four times the area.'
    nav = ('<a href="#ranking" id="jump-rank">Rank all diameters ↓</a> · <a href="../#catalogue">Search by rock or distance</a>'
           if full else '<a href="#catalogue">Search by name, rock or distance ↓</a>')
    return f"""<section id="compare" tabindex="-1" data-prefix="{prefix}" data-target="{target}">
<div class="toolbar"><span>{nav}</span><a href="#picker" id="jump" hidden>Choose another pair ↓</a></div>
<figure class="plate" tabindex="-1">
<figcaption>Diameters to scale · {escape(snapshot['edition'])} compilation</figcaption>
<div class="pair">{disc(a,'a',maximum,prefix)}{disc(b,'b',maximum,prefix)}</div>
<p id="ratio" aria-live="polite">{message}</p>
</figure>
<p id="tiny" {'' if ratio > 25 else 'hidden'}>Crosshairs mark the centre of the tiny circle. At this scale the circle itself may be too small to see.</p>
<div id="picker" hidden><div class="toolbar"><h2>Try another pair</h2><button type="button" id="show">View circles ↑</button></div><div class="presets">{buttons}</div>
<div class="fields"><label>First structure<select id="first">{options(rows,x)}</select></label>
<label>Second structure<select id="second">{options(rows,y)}</select></label></div></div>
<div class="familiar" id="familiar" hidden><label>Compare with a familiar distance<select id="unit">{units}</select></label>
<p id="lengths" aria-live="polite"></p></div>
<div class="toolbar"><a id="permalink" href="{target}{fragment(x,y)}">{'Link to this pair' if full else 'Compare this pair and rank all diameters →'}</a>
<details><summary>How the circles work</summary><p>Each diameter comes from the named row in <a href="{TABLE}">Schmieder and Kring, Table 1</a>. The larger circle fills its space. The smaller circle scales by the ratio of their published diameters. Squaring that ratio compares the areas of two ideal circles. Shading illustrates the rims. Actual structures may be irregular, eroded or buried.</p></details></div>
<noscript><p>Enable JavaScript to switch pairs. The starting comparison and all profiles are available here.</p></noscript>
</section>""" + (ranking(rows) if full else "")

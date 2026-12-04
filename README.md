# Crater Shelf

Compare the Canadian impact structures in Table 1 of Martin Schmieder and David A. Kring’s *Earth’s Impact Events Through Geologic Time* (2020). The paper describes the confirmed structures known to its authors in September 2019. The extract retains the authors’ recommended ages, uncertainty, bounds and cited dating evidence. Some impact structures are buried or eroded.

<!-- coolcode:guide -->
Start with Sudbury and Manicouagan. One has twice the diameter and four times the circular area. Try Montagnais beside Whitecourt to see a 45 km structure against one just 36 metres across. Open either circle for its age, or choose a city to rank structures by distance in the main search.
<!-- /coolcode:guide -->

## Source and interpretation

The Canadian subset comes directly from [Table 1](https://pmc.ncbi.nlm.nih.gov/articles/PMC6987741/#tb1) in [Schmieder & Kring (2020)](https://doi.org/10.1089/ast.2019.2085), licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). CoolCode selected the Canadian rows, converted degrees and minutes to decimal coordinates and calculated great-circle distances on a 6,371 km sphere. Ma means millions of years before present. Diameter refers to the structure as listed in the paper. A coordinate is the approximate listed centre. No location permission or key is needed. Searches and typed coordinates stay in the browser. External map links use the published crater coordinates.

## Comparing diameters

The [size comparison](https://coolcode.ca/cratershelf/compare/) and the main page use the published Diameter (km) field. Every pair shares a scale. Divide each diameter by the larger one to reproduce the drawing. Square the diameter ratio to compare ideal circular areas. The shaded rims are illustrative. The drawings cannot establish the shape of a surface feature, its depth or the area affected by an impact. A crosshair identifies circles below four percent of the larger diameter without enlarging them. The ranking bars use one scale for the full edition.

Each circle links to its Canadian profile. The numbered Table 1 links open the shared source table. Divide the published diameter by the chosen running or walking distance for an everyday comparison. The pair and optional reference length travel in the URL fragment, e.g. [Montagnais beside Whitecourt](https://coolcode.ca/cratershelf/compare/#a=montagnais&b=whitecourt&km=0.1). The initial circles, ranked widths and profile links work without scripts.

## Expand or customize

In `web/config.json`, add a `comparisons` entry as a label and two distinct catalogue IDs. The first pair supplies the static drawing. Add a `distances` entry as a label and positive length in kilometres. The first length is the default. Rebuild and run the checks below after editing.

Edit the featured structure IDs and starting locations in `web/config.json`. For example, add `["Ottawa", 45.4215, -75.6972]` to `locations`. Custom coordinates work without changing configuration. To reproduce the committed extract from Europe PMC, run `python3 scripts/refresh.py`, or pass `--xml article.xml` to read the same JATS source locally. The importer verifies the table structure and full Canadian subset. This fixed historical edition is unscheduled. To adopt another edition, review its publication, licence, definitions, checks and citations first.

## Build and publish

Run `node --test tests/*.test.mjs`, `python3 -m unittest discover -s tests -v` and `python3 scripts/build.py`. For browser checks, install `tests/browser-requirements.txt` and Playwright Chromium, then run `python3 tests/browser_smoke.py`. Set `CHROMIUM_PATH` to use an existing Chromium binary. Preview with `python3 -m http.server --directory dist 8000`. Push to main for the tested GitHub Pages publication. The offline build generates the comparison, individual profiles, directory and sitemap from the committed catalogue. [Published tool](https://coolcode.ca/cratershelf/)

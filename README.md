# NWAC AutoATES

Automated Avalanche Terrain Exposure Scale (ATES) maps for the 10 Northwest Avalanche Center (NWAC) forecast zones, served as map tiles for CalTopo and other web maps.

> [!WARNING]
> **Unvalidated model output. Not a substitute for the NWAC avalanche forecast, field observations, training or judgement.**
> These maps come from AutoATES run with its published default parameters. They have **no local calibration or field checking** for the Cascades or Olympics. The two model versions here disagree on 10–37% of terrain, depending on the zone. ATES describes terrain only, not current hazard. Simple terrain can still avalanche, and terrain the model calls Simple may sit under or beside a path it missed. Use at your own risk.

**Preview:** https://jrosiene.github.io/nwac-autoates/

## Add to CalTopo

**+ Add New Layer → Custom Source**, type **Tile**, max zoom as listed, then paste one URL template:

| Layer | URL template | Max zoom |
|---|---|---|
| ATES v3 (recommended starting point) | `https://jrosiene.github.io/nwac-autoates/tiles/v3/{Z}/{X}/{Y}.png` | 14 |
| ATES v2 | `https://jrosiene.github.io/nwac-autoates/tiles/v2/{Z}/{X}/{Y}.png` | 15 |
| v3 vs v2 disagreement | `https://jrosiene.github.io/nwac-autoates/tiles/v3_vs_v2/{Z}/{X}/{Y}.png` | 14 |

Add it as an overlay and use the opacity slider. Tiles start at zoom 10.

For offline use, the per-zone **MBTiles** files on the [Releases](https://github.com/jrosiene/nwac-autoates/releases) page import into CalTopo as map sheets (**+ Add → Map Sheet**).

## Legend

**ATES v2 and v3**

| Colour | Class |
|---|---|
| 🟩 green `#2e9e3e` | 1 Simple |
| 🟦 blue `#2f6fd6` | 2 Challenging |
| ⬛ black `#111111` | 3 Complex |
| 🟪 magenta `#cc2b8f` | 4 Extreme |
| clear | v3: non-avalanche terrain (class 0); both: outside NWAC zones |

**v3 vs v2**

| Colour | Meaning |
|---|---|
| clear | same class |
| 🟧 orange | v3 one class higher |
| 🟥 red | v3 two or more classes higher |
| 🟦 blue | v3 lower |

For this comparison, v2 was resampled to v3's 30 m grid by majority class, and v3's non-avalanche class counts as Simple.

## Coverage

All 10 NWAC zones as published at `api.avalanche.org` (December 2026): Olympics; West Slopes North, Central and South; Stevens Pass; Snoqualmie Pass; East Slopes North, Central and South; Mt Hood. About 44,600 km² in total. Where neighbouring zones share an edge, the terrain along it is mapped in both zone sheets.

## Method

**AutoATES v2.0** ([AutoATES/AutoATES-v2.0](https://github.com/AutoATES/AutoATES-v2.0), commit `3afcb49`)
- 10 m grid; USGS 3DEP 1/3″ DEM; NLCD 2021 tree canopy cover.
- Default parameters: PRA cutoff 0.15; Flow-Py α 24°, exponent 8, flux 0.003, max zδ 270 m; canopy thresholds 10/50/65%.
- Flow-Py was run through a numba port that matches the original to ~1e-14.
- 20 km tiles with 2 km buffers, mosaicked from tile cores only.

**AutoATES v3.0** ([AutoATES/autoATES-v3.0-issw](https://github.com/AutoATES/autoATES-v3.0-issw), commit `5558c16`)
- 30 m grid; JAXA AW3D30 DSM (the surface type v3 was calibrated on); NLCD 2021 tree canopy cover.
- Default parameters. Runout is from AvaFrame com4FlowPy 1.13, patched only to cut memory use; outputs were checked to be identical to the unpatched code.
- Run per zone, with a 5 km buffer.

v3 is more conservative than v2, mostly in forest and runout zones. The difference comes from its α18 "infrequent" runout and its slope-based forest rule, not from the change of elevation model: switching v3 from 3DEP to AW3D30 moved Simple by only 2–3 percentage points. Neither version is clearly the more reliable one for the Pacific Northwest without field validation.

`ates_v3_summary_by_zone.csv` (in Releases) gives class fractions and v2/v3 agreement for each zone.

## Data credits

- Elevation: U.S. Geological Survey 3D Elevation Program (public domain); ALOS World 3D-30m (AW3D30) © JAXA.
- Tree canopy: USDA Forest Service / MRLC, NLCD 2021 Tree Canopy Cover (public domain).
- Forecast zones: Northwest Avalanche Center via avalanche.org.
- Models: AutoATES v2.0 and v3.0 (Toft, Larsen, Hendrikx, Sykes, Schauer, Hetland and others); AvaFrame com4FlowPy.

This project is not affiliated with or endorsed by NWAC, the AutoATES authors or CalTopo.

## Licence

Map tiles and MBTiles: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Keep the warning above and the data credits when you redistribute.

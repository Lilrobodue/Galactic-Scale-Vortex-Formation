# Galactic Vortex Formation

An interactive journey in five scenes: the Milky Way, a collapsing cloud, a planet-making disk, eight growing planets, and the
solar system on any date from 1800 to 2050. One continuous zoom joins them. Scroll or pinch to travel, drag to turn, or press
"Fly the whole story".

**To open it:** double-click `index.html`, or visit the GitHub Pages site. It is one file with no build step and no libraries.
It needs a browser with WebGL2 (any current one). The only thing it loads from outside is its two fonts, and it works without them.

## What is calculated

| Scene | How |
|---|---|
| The Galaxy | Four arms and the Local Arm drawn as smooth spirals close to Reid et al. 2019 (the Sun 8.15 kpc out, where the galaxy turns at 236 km/s). The magnetic map colors each direction from Earth by how strongly the galaxy twists radio light on its way to us (Faraday rotation): 90 measured medians, one for every 4 degrees, from SPICE-RACS DR2 and, between 88 and 156 degrees, RMTable. A strip under the chart shows which way the field points. |
| Cloud collapse | 1.5 Suns of gas within 0.1 parsec of the center, falling with no pressure. Every grain follows its own Kepler ellipse (Ulrich 1976). You choose the starting spin and how much of it the magnetic brake takes. The middle of the picture is enlarged to show the disk. |
| Protoplanetary disk | The formulas of Formation Solver v2 with the settings of its run `runs/sun_432`: temperature, snow line and dead zone. The dust trap is marked where that run found it. Gaps after Kanagawa et al. 2015 and 2016, wakes after Rafikov 2002. Planet and star are drawn far too big. |
| Planet formation | Today's distances and masses, with a simple growth curve in between. A switch shows where solver v2, in that early run, put its own giants. |
| The solar system | JPL's approximate orbital elements. Distances are squeezed to fit, or shown to scale at the press of a button. Planets and Sun are far too big in both, the small ones most of all. |

The statements under each scene are tagged **Framework**, **Measured**, **Model** or **Open**.

## Sources

- The arms: Reid et al. 2019, [arXiv:1910.03357](https://arxiv.org/abs/1910.03357). The bar: Bland-Hawthorn and Gerhard 2016, [arXiv:1602.07702](https://arxiv.org/abs/1602.07702)
- How fast the arms and the bar turn: Dias et al. 2019, [arXiv:1905.08133](https://arxiv.org/abs/1905.08133); Castro-Ginard et al. 2021, [arXiv:2105.04590](https://arxiv.org/abs/2105.04590); Clarke and Gerhard 2022, [arXiv:2107.10875](https://arxiv.org/abs/2107.10875). The page turns both together at 28 km/s per kpc
- SPICE-RACS DR2: Thomson et al. 2026, [arXiv:2605.16917](https://arxiv.org/abs/2605.16917), CSIRO data collection [csiro:64891](https://data.csiro.au/collection/csiro:64891) (CC BY 4.0)
- RMTable v1.2.0: Van Eck et al. 2023, [arXiv:2305.16607](https://arxiv.org/abs/2305.16607), [doi:10.5281/zenodo.10963566](https://doi.org/10.5281/zenodo.10963566) (CC BY 4.0)
- Magnetic field strength near the Sun: Haverkorn 2015, [arXiv:1406.0283](https://arxiv.org/abs/1406.0283); strong Faraday rotation along the Sagittarius Arm: Shanahan et al. 2019, [arXiv:1911.08536](https://arxiv.org/abs/1911.08536)
- The cloud: Ulrich 1976; Li et al. 2014, [arXiv:1401.2219](https://arxiv.org/abs/1401.2219) (the magnetic brake); Girart et al. 2006 (hourglass fields); Tobin et al. 2020, [arXiv:2001.04468](https://arxiv.org/abs/2001.04468) (sizes of real young disks)
- The disk: Kanagawa et al. 2015, [arXiv:1505.04482](https://arxiv.org/abs/1505.04482), and 2016, [arXiv:1603.03853](https://arxiv.org/abs/1603.03853) (gaps); Rafikov 2002 (wakes); Bae et al. 2022, [arXiv:2210.13314](https://arxiv.org/abs/2210.13314) (what real disks look like)
- Growth: Dauphas and Pourmand 2011 (Mars); Kruijer et al. 2017, [doi:10.1073/pnas.1704461114](https://doi.org/10.1073/pnas.1704461114) (Jupiter, later than drawn here)
- [Lewis Vortex Model](https://lilrobodue.github.io/Lewis-Vortex-Model/): Formation Solver v2 and its test results. The version 1 figures that used to be on this page have been retired: that version had 30 dials for 8 answers.
- [JPL approximate positions of the planets](https://ssd.jpl.nasa.gov/planets/approx_pos.html); the colors of Uranus and Neptune: Irwin et al. 2024, [doi:10.1093/mnras/stad3761](https://doi.org/10.1093/mnras/stad3761); coastlines from Natural Earth

## The magnetic profile

`data/rm_profile.json` holds the 90 steps: the median strength within 5 degrees of the Milky Way's band, its 95% range, the median with its sign, which way the
field mostly points, and which of the two collections it came from. `tools/rm_profile.py` builds it from the two public files (both CC BY 4.0, not kept here).
Near the band these surveys can miss the very strongest twists, so the inner values are if anything too low.

## Links into a view

The address remembers what you are looking at, so you can share it. For example `#scene=system&date=1969-07-20`,
`#scene=disk&star=2&mass=318&at=7` or `#scene=galaxy&map=magnetic&look=40`.

Lewis × Lehto 2026. Part of the Unified Lewis Framework.

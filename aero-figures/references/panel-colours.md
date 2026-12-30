# Colour in scientific panels

## Decide which differences need colour

Look at every coloured mark, including inside the smallest crop. In the existing visual choices or panel evidence identify what quantity, change, shared identity or genuine contrast the colour encodes. Remove one hue mentally. If position or ordinary outlines already give the full reading and no identity must be tracked, leave the mark uncoloured. For explanatory connectors use pure black (#000000) for both shaft and head even on tinted backgrounds. Keep existing inner frames. Reserve colour for scientific encodings and explicit requests. Default to black connectors and hollow black-outlined units on white in a simple network. Layer depth alone needs no highlight. Keep colours when comparing branches or interventions and carry the same meaning through the figure. Reserve black lettering. Colour limits on a single trace still apply.

A palette supplies options, never a minimum number of hues. A second subfigure does not automatically call for a second pair. In particular do not allocate teal to intermediate nodes, tree leaves, velocity arrows and sample markers by habit. Use a second pair only when a second independent colour comparison actually needs it. Keep physical colormaps and measured quantities intact.

For a single trace use pure black. In a comparison, actively choose colours before plotting. Do not leave several identities in greyscale by default. Select the primary pair for a single comparison, the secondary pair for another independent comparison on the same page, and the experiment pair for a single calculation with measured points. For distribution and control plots use the appropriate named pair. Choose once for the figure, including insets. Retain identity for a single recurring member in a linked panel by its marker or key. Use black lettering throughout. Use shape or dashing as a second cue.

Use `blue, red = aero_style.series_colours(2, 'primary')` and pass each colour explicitly to the plotting functions. The generic Matplotlib cycle starts in black to protect lone traces. With three to five cases request the full count and test the smallest mark. For more cases choose an explicit expanded palette, ordered scale or facets. Never cycle identities silently.

| Role | Adapted values | Cue |
|---|---|---|
| primary | #113B79, #A32319 | Solid and dashed |
| secondary | #005B56, #632276 | Circle and diamond |
| experiment | #000000, #813B00 | Black line, ochre open points |
| statistics | #005288, #991339 | Shape or line type plus interval edge |
| control | #113B79, #A32319 | Cool and warm families |

For a physical body, use the colour of its associated design when this aids identification. Limit shading to shape, with a clear edge. Use neutral mesh lines and colour the relevant feature. For a calibrated field retain the physical zero, limits, units and shared key. Do not impose discrete colours on a continuous variable. For new figures map the entire physical range to a dark calibrated scale. Preserve its units, extrema and centre. Use labels or contour lines where colour alone is ambiguous. Keep high-contrast boundaries where a subtle band would vanish.

## Evidence behind the defaults

Selected examples, not journal frequency estimates. These samples are observations, while the pairs above are adaptations. Prefer native PDF vector colours. Raster samples below are approximate from the existing figure crop rendered 1800 pixels wide. Never infer meaning from pixel frequency alone.

- [AIAA Journal Fig. 15](https://arxiv.org/pdf/2305.06560#page=23) · [DOI](https://doi.org/10.2514/1.j062664) · rendered #2D2DFF, #D20000. Red and blue lines persist across six stations, with open experimental markers.
- [Journal of Fluid Mechanics Fig. 4](https://arxiv.org/pdf/2403.00263#page=5) · [DOI](https://doi.org/10.1017/jfm.2024.592) · vector #0000FF, #FF0000, #6394ED, #FFA078. Hue tracks gust direction and lightness separates strengths. Match curve and snapshot identities.
- [Physical Review Fluids Fig. 11](https://arxiv.org/pdf/2302.02902#page=14) · [DOI](https://doi.org/10.1103/physrevfluids.8.064701) · vector #0000C5, #0084FF, #920000, #FF0000. Cool and warm families separate control states, with variants for gust ratios.
- [Physical Review Fluids Fig. 5](https://link.aps.org/pdf/10.1103/PhysRevFluids.9.014602#page=7) · [DOI](https://doi.org/10.1103/physrevfluids.9.014602) · vector #632276. Purple circles and black squares distinguish incidence. Insets have their own continuous scale.
- [AIAA Journal Fig. 10](https://arxiv.org/pdf/2312.05320#page=20) · [DOI](https://doi.org/10.2514/1.j063440) · vector #009ADE, #FF1F5B, #CCEBF9, #FFD2DE. Blue and rose identify methods. Lighter envelopes follow the traces, with a separate dash code.
- [Journal of Fluid Mechanics Fig. 4](https://arxiv.org/pdf/2408.10675#page=12) · [DOI](https://doi.org/10.1017/jfm.2025.220) · vector #0000FF, #00FF00. Blue and green separate motions. Marks versus lines identify data sources. Check bright green after reduction.
- [Nature Fig. 4](https://arxiv.org/pdf/2407.18180#page=8) · [DOI](https://doi.org/10.1038/s41586-024-07755-9) · rendered #F89655. Orange and blue distinguish roll and pitch. Photography and trajectories use separate encodings.
- [Journal of Fluid Mechanics Fig. 1](https://arxiv.org/pdf/2509.17306#page=3) · [DOI](https://doi.org/10.1017/jfm.2025.10741) · vector #AA7941. Neutral grid lines preserve resolution. Use colour for the field or a physically selected feature.
- [AIAA Journal Fig. 11](https://arxiv.org/pdf/2305.06560#page=20) · [DOI](https://doi.org/10.2514/1.j062664) · rendered #9DC7DF, #FEE496. Surface pressure uses a continuous scale with black streamlines. Keep common normalization across views.
- [Journal of Fluid Mechanics Fig. 4](https://arxiv.org/pdf/2603.02472#page=5) · [DOI](https://doi.org/10.1017/jfm.2026.11364) · vector #2E67B2, #DA1A5D. Case outlines remain separate from the signed field scale. Layout reference only.

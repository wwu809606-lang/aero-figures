# Editable scientific figures

For compatible frameworks the [native composition helper](framework-compose.md#local-native-draft) builds a provisional PowerPoint, PDF and editable drawing plan from one semantic source. Keep the route program, not only the exported positions. Retain the unflattened source and the registered original crops. Follow the same figure delivery and proof workflow below.

For a new drawing in any family, build one editable model. No overall title, page heading, cover, repeated figure caption, chart title or title placeholder. Keep the subject clear through the marks. Preserve local frame names, panel IDs, legend entries, scales and units. Credit external material in notes and the caption. An untouched reference in a comparison can retain its own typography.

Set `"pptx": true` in the plan. Have the source write ID.pptx, editability.json and ID.pdf. Separate the native editable slide from an optional comparison deck. Keep live text, independent frames, connector endpoints, editable geometry, native series and workbooks for data charts where supported. For scientific constructions unsupported by a chart, retain individual editable paths and the exact inputs with the generating source. Observational images, field images and cited extracts remain separate registered PNGs with source, locator, crop and calibration. Never flatten the page, redraw a measured curve from appearance or call a raster chart data-editable.

Write the manifest from the design before export. Use a list with one record per slide. For a production job the list has one record.

```json
[{"no_title":true,"images":[],"labels":["Pressure","Velocity"],"native":3,"charts":0}]
```

Use the actual label strings in full, the original SHA-256 for each placed PNG including repeats and the expected minimum number of non-text geometries and native charts. This example sets no standard for figure content. Run `python3 -B scripts/figure_pptx.py ID.pptx editability.json` before proof. Export the actual source slide to proof/slide.pdf at intended width. Confirm font embedding and print size. Compare the exported page with the master. Move and edit a label, connector and image independently in a disposable copy. Compare chart values to source. Inspect even a structurally valid slide for disguised titles, wrong direction and occlusion. Review the delivery and the isolated rebuild as described in [workflow](workflow.md).

A local route is `python3 -B scripts/export_slide.py ID.pptx proof/slide.pdf --width-mm 178`. Use the actual chosen width. This uses a temporary LibreOffice profile with downsampling and JPEG compression disabled. If the exporter cannot see the intended font, supply `--fontconfig` pointing to a local fontconfig file. Check the embedded font names, smallest text and pixel identities afterward. When the PowerPoint is the master, create ID.pdf from the same verified render. The technical preflight is still required.

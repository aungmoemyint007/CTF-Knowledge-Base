# CATS — EXIF UserComment recovery

Category: Forensics / metadata / Base64. Locally verified by strict decoding and exact re-encoding; platform acceptance unknown.

## Method
Camera clue leads to EXIF ImageDescription and nested EXIF IFD UserComment (37510). Strip the eight-byte ASCII encoding marker, strictly decode Base64, validate flag framing and re-encode. GPS IFD was empty; ExifTool was unavailable, so Pillow was used successfully. Inspect nested IFDs rather than only top-level EXIF or JPEG COM segments.

## Reproduce
`python3 Solver-Scripts/cats_exif_solver.py CATS.jpeg` (Pillow required). Team-specific flag and handout omitted.

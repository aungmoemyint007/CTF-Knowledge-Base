# Audited Blend — decimal precision steganography

Category: Forensics / data steganography. Evidence-verified locally; platform acceptance unknown.

## Detection and recovery
Preserve CSV prediction strings, count fractional widths, isolate the rare width, and sort by numeric ID. In the supplied handout 1,171 of 1,200 rows had six fractional digits and 29 had seven. The anomalous suffixes are three-digit decimal ASCII codes. The first four decode to HVM{ and the last to }. The full decoded string matched the expected flag format. Team-specific flag and original handout omitted.

## Reproduce
`python3 Solver-Scripts/audited_blend_solver.py audited-blend.zip`

## Failed hypotheses and lessons
The seventh digit alone yielded a numeric string rather than a flag. Test the final three digits as ASCII instead. Preserve trailing zeroes, do not parse predictions as floats, and sort IDs numerically rather than lexicographically or in export order. The reported score was not needed or independently verified. A first generated script had overescaped regexes; corrected and reran successfully.

## Transferable detection
Use precision histograms, formatting outliers, numeric ordering and suffix decoding on ML submissions, telemetry and fixed-width exports. Verify expected framing; do not assume all datasets use the same width or encoding.

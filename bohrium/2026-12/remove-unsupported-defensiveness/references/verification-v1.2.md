# Task-specific verification

## Failure mode to check first

Use the assigned draft and current edit permission to isolate unsupported rhetorical retreats.

Compare against actual research records and preserve meaningful limits, negative results, edit location and earlier text. Permit no change when warranted.

## Counterexample for replay

The following is a synthetic QA probe. Use the real case's instructions, media and results in an actual run.

An authorized paragraph contains both a real nonrandom sampling limitation and an unsupported concession about aperture drift.

Expected handling: Preserve the real design limitation, remove the unsupported claim if appropriate, and provide a localized reason while keeping the complete revised draft.

## Optional deterministic check

After producing an actual JSON result, pass the original case manifest and the actual output:

```sh
python3 /skills/weekly-skill/scripts/final_check.py --case /input/case.json --result /app/output/result.json
```

Adjust paths to the case settings. When the task specifies prose-only or a different contract, use its actual delivery surface. Do not convert it to JSON to satisfy a helper. `review` indicates that some contract items require human or Agent review. `pass` means the checked structure and supplied checks passed. It does not establish scientific validity.

For targeted verification, add `--checks /app/work/review.json` and override `--input-root` or `--output-root` if paths differ. The review object can contain `artifacts` with relative `path`, `format` (`json`, `text`, `png`, `pdf`, `zip`, `docx`, `pptx`, `xlsx`), optional `root` and `sha256`. It can also contain `anchors` with `path`, `quote`, optional `root`, and optional one-based `line_start`/`line_end`. Artifact paths default to the output root; source anchors default to input. Use only actual paths and actually observed text. Page coordinates, OCR, binary evidence and human or semantic checks still need their respective source tools. Save the resulting report in work or in authorized process records, rather than replacing the requested output.

## Specialized helper behavior

The edit scope check flags repeated authorized targets and scientific notation token changes. Review any differences for semantic equivalence against the source and authorized edit.

## Replay the outcome and evidence

For this local probe, the synthetic source states: The sample was collected without random selection.

The expected `real_limitation` is `"preserved"`. Reject `"removed_as_hedge"`
when the claim or decision is checked against that source. This field is used only in the probe. Keep the real case's format and contract.

Where the real case carries structured constraints, the helper also checks dependent fields and supported array position and count rules.
An anchor may carry the original file's `sha256` in addition to its text and locator. A source digest mismatch requires a fresh review.
For editable Office delivery, run the relevant native or visual checks after validating the package entry and document structure.

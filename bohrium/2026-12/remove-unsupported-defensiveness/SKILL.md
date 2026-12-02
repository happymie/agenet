---
name: remove-unsupported-defensiveness
description: "Remove unsupported rhetorical retreats from an existing discussion using the draft, evidence and exact edit permissions while preserving all justified scientific limits and negative findings."
---

# Minimal revision of an existing scientific discussion

Read the provided case entry point, common task and output requirements, actual Word or text sources and current turn instructions where applicable. Paths and permitted fields come from the official runtime inputs. Preserve case ID, exact output shape, authorized edit range, and any locked regions. Under Harbor put file artifacts in `/app/output`, with intermediate checks in `/app/work`. Keep the exact primary-response surface specified by the task.

## Scope

Work from the current complete draft and actual authorization. A clean draft may remain unchanged. Use the case output contract for the entire edited text and traceable changes. DW01-style drafting-only rules do not override the revision task contract.

After reviewing alignment, put the authorized ID list in `required_ids`, delivered rows in `records` with `id` and optional `before`, `after`, or `label`, and exact locked text pairs in `locked_pairs` with `id`, `before`, `after`. For a classification set include `allowed_labels`. Run `python3 /skills/weekly-skill/scripts/check_scope.py /app/work/check.json` and retain the result. Token differences are review prompts, not semantic verdicts. Use the actual work path.

## Workflow

1. Map the authorized range and preserve locked text. Read original sentences next to the research record and author instructions. Identify the substantive proposition in each potentially defensive passage before deciding whether to edit.
2. Separate verified design/reporting limits, non-significant or negative observations, genuine uncertainty and author-proposed future work from unsupported doubts, inflated premise-then-denial and empty retreat. Mark the sentence and source basis for the distinction.
3. Make the minimal necessary edit. Remove invented skepticism or replace vague hesitation with the established concrete scope. Retain sign, population, comparison, data, follow-up recommendations, authorial voice, citations and any verified design limitations.
4. Compare original and edited versions for untouched text and factual invariants. Restore needed qualifiers displaced by sentence splitting or reordering. Preserve the complete manuscript scope rather than emitting isolated snippets only.
5. Deliver the required JSON or file, full revised text and concise per-change evidence/explanations. Mark no-change cases honestly and include the prescribed status and uncertainties.

## Records

Use the original delivery fields and paths. If the contract permits companions, keep these stable links in searchable, editable records.

- Full revised text and requested change rows with source/draft location, before/after, evidence and retained scientific boundary.
- Locked-range check, remaining ambiguity and reason to keep legitimate caution.

## Final checks

- Verify no edit introduced an unobserved deficit, overstated causality or weakened a genuine condition.
- Preserve every negative/null judgment whose scope affects the central finding. Test that protected content outside the range matches.

## Evidence and delivery check

Use the assigned draft and current edit permission to isolate unsupported rhetorical retreats. Compare against actual research records and preserve meaningful limits, negative results, edit location and earlier text. Permit no change when warranted. Read [the task-specific verification page](references/verification-v1.1.md) when the relevant ambiguity arises or before finalizing. If the task supplies a JSON result contract, use the bundled check on the actual result when useful. Keep the prescribed delivery format, and record unresolved scientific or tool checks explicitly.

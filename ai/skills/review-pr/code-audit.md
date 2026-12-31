# Code audit

Keep the audit read-only.
Use the section for the current stage.
Use the catalog and defense instructions below across stages.

## Plan

Apply the catalog below to each proposed change.
Name the existing code to reuse.
Require a caller or contract for each new layer, compatibility path and defensive check.
Specify a fault that each proposed test must detect.
Record these decisions in the phase checks.

## Build

Include the phase checks and catalog in each implementation brief and reviewer brief.
Have the reviewer read each affected source and test file in full.
Check for the same logic elsewhere.
Use the defense below before step 6 for each audit finding.
Keep unrelated cleanup outside the phase.

## Full audit

Run this section during verification and PR review.
Search the web for real examples of each catalog item in AI-generated code.
Use generic queries without private code or names.
Add the links and failure examples to the catalog for this run.
Mark gaps in the research.
Use local evidence for each finding.

### Catalog

- Tests that still pass with a wrong result or a missing effect
- Wrappers that only pass arguments and results through
- Comments that repeat the code
- Compatibility paths without a supported consumer
- Checks for states that the input contract excludes
- Copies of the same decision in different files or functions

### Coverage

List every source and test file at the reviewed revision, including new files in the change.
Split the list among parallel read-only agents.
Use batches when slots fill.
Give each agent the revision, its paths and the catalog with this brief:

> Read every assigned file in full.
> Report the ranges you read and each gap.
> Trace each catalog match and each real bug to its cause.
> Return paths, inclusive line ranges, evidence, and the behavior at risk.
> List repeated decisions with their locations for comparison across batches.

Compare decisions across batches.
Check the returned ranges against every file from start to end.
Assign each gap again.
Never sample or claim complete coverage with gaps.
Repeat the audit if the reviewed code changes.

### Defense

Send each finding from the audit and all lenses to a fresh agent other than its finder.
Run independent defenses in parallel.
Give each defender the revision, finding and repository access with this read-only brief:

> Make the strongest case for keeping the code.
> Trace imports, configuration, entry points, build scripts, dynamic loading and public contracts.
> Check packages, installers, downstream users and forks.
> Identify the guarantee or failure path that decides the case.
> Cite paths and lines or external evidence.
> Return keep, proven or uncertain with reasons and access gaps.

Resolve disagreements against the source.
Keep uncertain code out of removal totals.
Without dispatch, record incomplete independent review and leave candidates unconfirmed.

### Report

Merge findings by cause across agents and review lenses.
Subtract required new lines from estimated savings.
Assign each removable line to one group by revision, path and line number.
Count only deletions that preserve behavior.
Exclude retained copies and bug fixes from savings.
Report coverage, gaps, catalog links and agent assignments under `## Code audit` after the Automated checks table.
For each type, give paths, ranges, unique removable lines, risk and the defense result.
Give the total once.
List real bugs separately with triggers and impact.
Use the normal review format for proven issues in the change.
Keep unrelated findings and optional cleanup in this subsection, outside verdicts, fixes and PR comments.

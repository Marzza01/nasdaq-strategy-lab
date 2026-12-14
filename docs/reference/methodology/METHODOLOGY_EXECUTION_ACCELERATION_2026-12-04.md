# NASDAQ Strategy Lab ? execution acceleration protocol
Date: 2026-12-04
Status: user-approved operating method

## Mandatory phase order
1. Fede model: finish and validate the Fede methodology and first independent model.
2. Fabio model: finish and validate Fabio's methodology and second independent model.
3. Mixed model: only then combine the independently validated methods and build the third model.

The three models remain distinct: Fede-inspired, Fabio-inspired, and Mixed.

## Active work limit
Only two task IDs may be in_progress at once. The initial active pair is F01 (Daily Bias) and F02 (internal/external structure). All other non-blocked study tasks are pending (queued), not erased or restarted. Their existing evidence, evidence notes and blockers are retained. V01-V08 remain blocked by their real dependencies.

Promote the next dependency-ready task only when an active task is closed or explicitly blocked. Do not start Fabio's active phase until the Fede core model is source-adjudicated and independently reproducible. Do not start the Mixed model until both independent models are frozen and validated.

## Definition of a useful work block
Every block must produce at least one of:
- a source-backed methodology rule with explicit conditions and invalidation;
- a tested, executable implementation of an already supported rule;
- a reproducible case adjudication;
- a concrete dependency resolution or a precise blocker that prevents further progress.

A block must not be considered progress merely because it creates another inventory, exploratory report, descriptive feature, or unbounded source search.

## Speed and persistence controls
- One bounded deliverable per work block.
- Prefer the smallest useful implementation slice.
- Run focused tests immediately after the change.
- Commit verified work before starting the next block.
- No long uncheckpointed operations; split work before a cancellation window.
- Reuse existing evidence and code; do not repeat research without a named unresolved question.
- If a source cannot resolve a rule promptly, record what is missing and continue with another dependency-ready item.
- Keep all assumptions labeled; never promote a proxy to an original-author rule.
- Keep all previously recorded research when a task is queued.

## Scope and safety
No strategy P&L claims, parameter optimization, trading signals or live orders until source-backed rules, complete decision examples, execution/invalidation/exit logic, costs and independent validation gates are satisfied. The Mixed model remains last.

## Initial execution queue
- Active: F01, F02.
- Queued: F03-F10 and A01-A10, preserving all existing evidence.
- Blocked: V01-V08.
- Exact task order remains unchanged in reports/methodology_task_tracker_2026-12-03.json.

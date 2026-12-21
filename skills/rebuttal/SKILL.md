---
name: rebuttal
description: "Workflow 4: Submission rebuttal and revision pipeline. Parses external reviews, enforces coverage and grounding, drafts venue-compliant author responses or revised manuscripts, and manages follow-up rounds. Use for rebuttal, author response, major/minor revision, or replying to external reviewers."
argument-hint: "[paper-path-or-review-bundle]"
allowed-tools: Bash(*), Read, Grep, Glob, Write, Edit, Skill, WebSearch, WebFetch, mcp__codex__codex, mcp__codex__codex-reply, mcp__manual_review__review, mcp__manual_review__review_reply, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Workflow 4: Rebuttal

> **Before each reviewer slot**, follow [Selectable Reviewers](../shared-references/reviewer-backends.md):
> resolve invocation → `.aris/reviewer.json` → Claude Code default (Codex MCP)
> with `reviewer_route.py` through the canonical helper resolver, preserving this
> slot's tier, fresh contexts, source/image inputs and deterministic gates.
> Codex examples/pins below apply only to `backend=codex`; other routes use their
> own first-call/reply contract. Save the route and actual returned identity;
> unavailable selections are `REVIEW_UNAVAILABLE`. Classify acceptance from actual
> families/completion/scope. Forward invocation reviewer/model/effort overrides
> to reviewer-bearing children. Generation workers are unchanged.


Prepare and maintain a grounded, venue-compliant rebuttal for: **$ARGUMENTS**

At Phase 0, read [Author response and revision protocol](references/author-response-protocol.md). It supplies this fork's venue verification, project-compute, writing, revised-manuscript, reviewer-timeout, and authorized-publication rules. Apply it to resumed work without resetting `REBUTTAL_STATE.md`; do not load the full paper-final-review workflow merely to borrow its prose principles.

## Scope

This skill is optimized for:
- **text-only rebuttal** under strict character/word limits (e.g. ICML single-document)
- **per-reviewer thread responses** where each reviewer renders independently (e.g. OpenReview-style)
- **venue-authorized revised manuscripts**, including major/minor revision and combined response-plus-revised-PDF workflows
- **multiple reviewers** with shared and reviewer-specific concerns
- **follow-up rounds** after the initial rebuttal
- safe drafting with **no fabrication**, **no overpromise**, and **full issue coverage**

This skill does **not**:
- generate new theorem claims automatically
- assume that new experiments, a revised PDF, or system publication are permitted without checking the venue and this paper's authorization

Verified project results, user-confirmed derivations, and approved commitments can be incorporated with recorded provenance. An authorized evidence sprint and submission are governed by the linked protocol.

## Lifecycle Position

```text
Workflow 1:   idea-discovery
Workflow 1.5: experiment-bridge
Workflow 2:   auto-review-loop (pre-submission)
Workflow 3:   paper-writing
Workflow 4:   rebuttal (post-submission external reviews)
```

## Constants

- **VENUE = `ICML`** — Default venue. Override if needed.
- **DELIVERABLE_MODE = `venue_verified`** — Determine `text_response`, `revised_manuscript`, or `combined` from the actual venue process. Do not assume text-only when a major/minor revision can replace the paper PDF.
- **REVIEWER_MODEL = `gpt-6-astra`** — Default model for the Codex backend. Used for internal stress-testing. Manual backend uses a model the user chooses — it must be a recognized model from a different family (OpenAI, Anthropic, Google, DeepSeek, Moonshot/Kimi, Qwen).
- **REVIEWER_BACKEND = `codex`** — Default: Codex MCP (xhigh). Override with `— reviewer: oracle-pro` for Oracle MCP, or `— reviewer: manual` for Manual Review MCP. If the selected backend is unavailable, record `REVIEW_UNAVAILABLE` and use the linked protocol's self-check fallback; do not silently switch backends or claim the external review passed. See `shared-references/reviewer-routing.md`.
- **MAX_INTERNAL_DRAFT_ROUNDS = 2** — draft → lint → revise.
- **VENUE_MODE = `single_document`** — `single_document` for one shared author response, or `per_reviewer_thread` when each reviewer thread renders independently. Confirm the venue/interface before drafting if unclear. Affects Phase 4/7 output shape.
- **STRESS_TEST_ROUNDS_BASE = 1** — One external reviewer critique round on the full response set. Add focused rounds for `reviewer_priority: pivotal` responses, terminating when the reviewer returns no new substantive issues. Hard cap at 5.
- **MAX_FOLLOWUP_ROUNDS = 3** — per reviewer thread.
- **AUTO_EXPERIMENT = false** — Generic fallback. Under the linked protocol, switch on the evidence sprint only when the venue permits new results and the user's current rebuttal request authorizes Neda work; display estimates before on-demand submission. Otherwise present the evidence gap without running a job.
- **QUICK_MODE = false** — When `true`, only run Phase 0-3 (parse reviews, atomize concerns, build strategy). Outputs `ISSUE_BOARD.md` + `STRATEGY_PLAN.md` and stops — no drafting, no stress test. Useful for quickly understanding what reviewers want before deciding how to respond.
- **REBUTTAL_DIR = `rebuttal/`**
- **RENDER_HTML = true** — When `true` (default) and `rebuttal/REBUTTAL_DRAFT_rich.md` exists, auto-render that detailed draft to HTML after Phase 6 / Phase 8 finalization. Uses **full Codex review gate** (render fidelity matters). The exact submission-field source `PASTE_READY.txt` and revised paper PDF are NOT rendered to HTML. Set `false` to skip, or pass `— render html: false`.

> Override: `/rebuttal "paper/" — venue: NeurIPS, character limit: 5000`

## Reviewer Calling Convention

When calling the reviewer for stress-testing, branch on REVIEWER_BACKEND:

**If REVIEWER_BACKEND = `codex`:**
  Use `mcp__codex__codex` for new review threads.
  Use `mcp__codex__codex-reply` for follow-up rounds (reuse threadId).

**If REVIEWER_BACKEND = `manual`:**
  Use `mcp__manual_review__review` for new review threads with:
    prompt: [exact same prompt that would go to Codex]
    config: {"model_reasoning_effort": "xhigh", "executor_model": "<actual executor model>", "require_reviewer_model": true}
  Save the returned `threadId`.
  Use `mcp__manual_review__review_reply` for follow-up rounds with:
    threadId: [saved manual-review threadId]
    prompt: [follow-up prompt]
    config: {"model_reasoning_effort": "xhigh", "executor_model": "<actual executor model>", "require_reviewer_model": true}

Prompt fidelity: the manual prompt must be exactly the same text that Codex would receive.
Review tracing applies equally to both backends.

## Required Inputs

1. **Paper source** — reviewer-visible submitted PDF, LaTeX directory, or narrative summary for a text response; a revised-manuscript mode requires the actual editable manuscript source and build path, or an explicit user-authorized reconstruction plan
2. **Raw reviews** — pasted text, markdown, or PDF with reviewer IDs
3. **Venue rules** — venue name, current response/revision limits, whether text, a revised PDF, or both are allowed, and rendering mode (one shared response or independent reviewer threads); verify the official process and interaction timeline as described in the linked protocol
4. **Current stage** — initial rebuttal or follow-up round

If these are not supplied, first inspect the project records and accessible official venue sources. Mark an unresolved item explicitly; ask only when it blocks a dependent action. Do not infer a venue rule from the ICML default.

## Safety Model

Three hard gates — if any fails, do NOT finalize:

1. **Provenance gate** — every factual statement maps to: `paper`, `review`, `verified_project_result`, `user_confirmed_result`, `user_confirmed_derivation`, or `future_work`. No source = blocked. A new result is `verified_project_result` only after checking raw output and recording the verification.
2. **Commitment gate** — every promise maps to: `already_done`, `approved_for_rebuttal`, or `future_work_only`. Not approved = blocked.
3. **Coverage gate** — every reviewer concern ends in: `answered`, `deferred_intentionally`, or `needs_user_input`. No issue disappears.

## Workflow

### Phase 0: Resume or Initialize

1. Read the linked author-response protocol and the project's entrance, status, and compute files. Ask whether to change current Neda CPU/GPU limits for this response/revision phase; if unanswered, continue under the recorded project limits.
2. If `rebuttal/REBUTTAL_STATE.md` exists → resume from recorded phase; otherwise → create `rebuttal/` and initialize needed output documents.
3. Load the reviewer-visible submitted paper, reviews, venue rules, verified project evidence, and this paper's submission authorization. Select the venue-permitted deliverable mode before drafting or editing a revised manuscript. If revision is required but editable source or a reliable build path is missing, report that blocker before promising a revised PDF.

### Phase 1: Validate Inputs and Normalize Reviews

1. Verify venue rules and interaction/editability from the live interface, official messages, and CFP/author instructions where available; record sources, unknowns, and conflicts in `rebuttal/VENUE-RULES.md`.
2. Normalize all reviewer text into `rebuttal/REVIEWS_RAW.md` (verbatim)
3. Identify and preserve the exact paper PDF the reviewers saw; record metadata and selected deliverable mode in `rebuttal/REBUTTAL_STATE.md`.
4. If a rule needed for the next action remains ambiguous, pause that action and ask.

### Phase 2: Atomize and Classify Reviewer Concerns

Create `rebuttal/ISSUE_BOARD.md`.

For **every** atomic concern, without a top-three cutoff:
- `issue_id` (e.g., R1-C2)
- `reviewer`, `round`, `raw_anchor` (short quote)
- `issue_type`: assumptions / theorem_rigor / novelty / empirical_support / baseline_comparison / complexity / practical_significance / clarity / reproducibility / other
- `severity`: critical / major / minor
- `reviewer_stance`: positive / swing / negative / unknown
- `reviewer_priority`: standard / pivotal
  - `pivotal` — a reviewer whose response is likely to affect the decision if addressed well: low or borderline rating, addressable concerns, and enough confidence/influence to matter. Phase 3 allocates extra drafting and stress-test budget here.
- `response_mode`: direct_clarification / grounded_evidence / nearest_work_delta / assumption_hierarchy / narrow_concession / future_work_boundary / structural_distinction
  - `structural_distinction` — for "your method reduces to X / is just generic Y / is subsumed by Z" attacks. Pattern: agree on the local reduction; show the structural feature your parameterization preserves that X/Y/Z does not capture, backed by a concrete mechanism (theorem dependency, derivation step, or empirical consequence). Never use rhetorically without the supporting mechanism.
- `status`: open / answered / deferred / needs_user_input

### Phase 3: Build Strategy Plan

Create `rebuttal/STRATEGY_PLAN.md`.

1. Identify 2-4 **global themes** resolving shared concerns
2. Choose **response mode** per issue
3. When a text response is required, build a **character budget** (10-15% opener, 75-80% per-reviewer, 5-10% closing) for `single_document` mode or per-thread word/char targets for `per_reviewer_thread` mode. For a revised manuscript, apply the venue's separate paper and revision limits.
4. **Identify pivotal reviewer(s)** — reviewers whose vote or confidence shift would most affect the decision, especially when concerns are addressable rather than ideological. Mark them `reviewer_priority: pivotal` in `ISSUE_BOARD.md`. There may be more than one. Allocate disproportionate drafting + stress-test budget here.
5. Identify **blocked claims** (ungrounded or unapproved)
6. Rank every issue by decision impact, response feasibility, remaining time, and compute. Briefly tell the user each reviewer's stance, the full prioritized issue list, the most consequential concerns, evidence gaps, and a qualified outlook; do not fabricate a numerical acceptance probability.
7. If unresolved blockers → pause and present to user
  A verdict-bearing manual response MUST begin with
  `Reviewer-Model: <exact-model-id>` — pass the model THIS session is actually
  running as in `executor_model`. Missing, unknown, or same-family identity
  cannot acquit; emit `REVIEW_UNAVAILABLE` rather than guessing. If the executor
  model cannot be named, manual review's cross-family claim is unprovable — say
  so in the report instead of asserting it.


**QUICK_MODE exit**: If `QUICK_MODE = true`, stop here. Present `ISSUE_BOARD.md` + `STRATEGY_PLAN.md` to the user and summarize: how many issues per reviewer, shared vs unique concerns, recommended priorities, and evidence gaps. The user can then decide to continue with full rebuttal (`/rebuttal — quick mode: false`) or write manually.

### Phase 3.5: Evidence Sprint (when AUTO_EXPERIMENT = true)

**Skip entirely if `AUTO_EXPERIMENT` is `false` — instead, pause and present the evidence gaps to the user.**

If the strategy plan identifies issues that require new empirical evidence (tagged `response_mode: grounded_evidence` with `evidence_source: needs_experiment`):

1. Generate a mini experiment plan from the reviewer concerns and show it to the user before submitting jobs:
   - What to run (ablation, baseline comparison, scale-up, condition check)
   - Success criterion (what result would satisfy the reviewer)
   - Estimated CPU/GPU hours, elapsed time, completion chance before the deadline, and any actual paid cost

2. If the venue permits the result and current project authorization covers the Neda resources, invoke `/experiment-bridge` with the mini plan without waiting for another approval:
   ```
   /experiment-bridge "rebuttal/REBUTTAL_EXPERIMENT_PLAN.md"
   ```

3. Wait for results, then update `ISSUE_BOARD.md`:
   - Tag completed experiments as `verified_project_result` only after script-based checks against raw output; otherwise keep them unverified
   - Update evidence source for relevant issue cards

4. If experiments fail or are inconclusive:
   - Switch response mode to `narrow_concession` or `future_work_boundary`
   - Do NOT fabricate positive results

5. Save experiment results to `rebuttal/REBUTTAL_EXPERIMENTS.md` for provenance tracking.

**Time guard**: If a result cannot finish before the response deadline, do not promise or include it in that response. It may continue for a permitted later manuscript revision under the current compute authorization; record the distinction.

### Phase 4: Draft Initial Rebuttal

When the selected deliverable mode includes a text response, create the draft artifact(s) per `VENUE_MODE`:
- `single_document` mode → one `rebuttal/REBUTTAL_DRAFT_v1.md`
- `per_reviewer_thread` mode → one `rebuttal/Reviewer_<ID>_response.md` per reviewer (no top-level `REBUTTAL_DRAFT_v1.md`)

When the mode includes a revised manuscript, also edit the paper source and build a new PDF under the linked protocol. Keep the submitted PDF unchanged and map all actual paper edits to reviewer issues in `REVISION_PLAN.md`. A revised-manuscript-only venue does not require a placeholder text response.

**Structure depends on `VENUE_MODE`:**

- `single_document` — one `REBUTTAL_DRAFT_v1.md`:
  1. Short opener — thank reviewers + 2-4 global resolutions
  2. Per-reviewer numbered responses — answer → evidence → implication
  3. Short closing — resolved / remaining / acceptance case

- `per_reviewer_thread` — one self-contained `Reviewer_<ID>_response.md` per reviewer:
  1. Brief acknowledgment of that reviewer's main thrust
  2. Numbered W#/Q# responses (answer → evidence → implication)
  3. Optional shared experimental-setup paragraph (see "Reusable setup block" below)
  - Each file must be readable standalone. No "see Reviewer X's response" references. No global opener.

Default reply pattern per issue: direct answer → enough relevant, grounded evidence to resolve that concern → precise implication or authorized manuscript change. Do not impose a fixed sentence or evidence count.

**Reusable setup block (per_reviewer_thread mode).**
If multiple reviewer-thread responses need the same experimental setup or metric definitions, write a canonical `SETUP_METRICS_BLOCK.md`. Reuse it consistently in each reviewer file that needs it. Target ≤ 150 words; expand only with genuinely reviewer-specific additions inline. Change-once-update-everywhere prevents drift across threads.

Heuristics from successful rebuttals (content):
- Evidence > assertion
- Global narrative first, per-reviewer detail second (single_document mode only)
- Concrete numbers for counter-intuitive points
- Name closest prior work + exact delta for novelty disputes
- Concede narrowly when reviewer is right
- For theory: separate core vs technical assumptions
- Answer friendly reviewers too

**Reviewer-defensive moves:**
- **Relevant and sufficient evidence per concern.** Give each reviewer the verified numbers, setup details, uncertainty, or multiple independent anchors needed for *that reviewer's* specific ask. Remove unrelated metrics and repetition before cutting evidence necessary to understand the answer.
- **Pre-registered calibration phrasing.** When a threshold or hold-out was fixed before generated samples were inspected, say so explicitly with a phrase like "set on hold-out before any generated sample was inspected." Defuses cherry-pick attacks at near-zero word cost. Only use when actually true.
- **Surface non-obvious design choices upfront.** If the experimental setup has a non-obvious caveat (compute-matched ≠ epoch-matched, atypical seed protocol, restricted parameter subset, etc.), name it concretely with numbers where they clarify the design choice. Pre-empts adversarial reverse engineering.
- **Structural distinction over denial.** When a reviewer claims your work reduces to / is subsumed by a generic framework, do not deny the reduction. Identify the structural feature your parameterization preserves that the generic framework does not — see `response_mode: structural_distinction`.
- **Concede without surrendering the claim.** When the reviewer is partly right, explicitly accept the local point, then state what remains true and why it still supports the paper's contribution. Pair the concession with the preserved theorem, mechanism, empirical result, or scope condition.

Hard rules:
- NEVER invent experiments, numbers, derivations, citations, or links
- NEVER promise what user hasn't approved
- If no strong evidence exists, say less not more

**`single_document` text-response mode only**: also generate `rebuttal/PASTE_READY.txt` (the exact venue-field source, with its actual markup if supported, and an exact character count). In `per_reviewer_thread` mode skip this artifact — each `Reviewer_<ID>_response.md` is itself the paste target for its thread. In `revised_manuscript` mode without a text field, skip paste-ready text and validate the revised PDF instead.

Also generate `rebuttal/REVISION_PLAN.md` — the **overall revision checklist**.

This document is the single source of truth for every paper revision promised (explicitly or implicitly) in the rebuttal draft. It exists so the author can track follow-through after the rebuttal is submitted, and so the commitment gate in Phase 5 has a concrete artifact to validate against.

Structure:

1. **Header**
   - Paper title, venue, applicable text and/or revised-paper limits, rebuttal round
   - Links back to `ISSUE_BOARD.md`, `STRATEGY_PLAN.md`, and the actual response draft and/or revised manuscript

2. **Overall checklist** — a single flat GitHub-style checklist covering **every** revision item, so the author can tick items off as they land in the camera-ready / revised PDF:

   ```markdown
   ## Overall Checklist

   - [ ] (R1-C2) Add assumption hierarchy table to Section 3.1 — commitment: `approved_for_rebuttal` — owner: author — status: pending
   - [ ] (R2-C1) Clarify novelty delta vs. Smith'24 in Section 2 related work — commitment: `already_done` — status: verify wording
   - [ ] (R3-C4) Add runtime breakdown figure to Appendix B — commitment: `future_work_only` — status: deferred, note in camera-ready
   - ...
   ```

   Checklist items must be **atomic** (one paper edit per line) and each must reference its `issue_id` so it maps back to `ISSUE_BOARD.md`.

3. **Grouped view** — the same items regrouped by (a) paper section/location and (b) severity, so the author can plan the revision pass efficiently.

4. **Commitment summary** — counts of `already_done` / `approved_for_rebuttal` / `future_work_only`, plus any `needs_user_input` items that are blocking.

5. **Out-of-scope log** — reviewer concerns that will **not** trigger a paper revision (e.g. `deferred_intentionally`, `narrow_concession` with no edit), with a one-line reason each. This keeps the checklist honest: nothing silently disappears.

Rules for `REVISION_PLAN.md`:
- Every checklist item must map to at least one `issue_id` from `ISSUE_BOARD.md`.
- Every promise in the actual response draft that implies a paper edit must appear as a checklist item; every implemented revised-manuscript edit must map to an issue or approved change. Missing mappings are commitment-gate violations.
- Never add items that are not backed by the draft or by user-confirmed evidence.
- On rerun / follow-up rounds, update checkbox state in place rather than regenerating from scratch.

### Phase 5: Safety Validation

Run all lints:
1. **Coverage** — every issue maps to draft anchor
2. **Provenance** — every factual sentence has source
3. **Commitment** — promises are approved, every paper-edit promise maps to `REVISION_PLAN.md`, and the plan agrees with the actual revised manuscript when one is allowed
4. **Tone** — flag aggressive/submissive/evasive phrases
5. **Consistency** — no contradictions across reviewer replies
6. **Limit** — exact text-field character/word count and/or revised-PDF page/format limits as applicable; compress without dropping critical answers or necessary evidence
7. **Thread-local context** (`per_reviewer_thread` mode only) — each reviewer file must be intelligible without reading any other reviewer file. Flag any "see Reviewer X" references or undefined terms that rely on cross-thread context.
8. **Adversarial design-choice scan** — for each experimental claim, ask: "Could a hostile reviewer find a non-obvious design choice (compute-match, frozen subset, sampling protocol) that I haven't disclosed?" If yes, disclose the consequential choice concisely in the response or revision. Narrower than provenance; focused on *design choices* not factual sources.
9. **Revision fidelity** — when a revised PDF is permitted, compile the actual paper source and compare its claims, numbers, section references, page limit, anonymity, and metadata with the response and `REVISION_PLAN.md`.

### Phase 6: External Reviewer Stress Test

Use the selected backend. *For codex:*

> Resolve this reviewer slot first; the following is the `backend=codex` example.

```
mcp__codex__codex:
  model: gpt-6-astra
  config: {"model_reasoning_effort": "xhigh"}
  prompt: |
    Stress-test this rebuttal draft:
    [raw reviews + issue board + response draft and/or revised manuscript + venue rules]

    1. Unanswered or weakly answered concerns?
    2. Unsupported factual statements?
    3. Risky or unapproved promises?
    4. Tone problems?
    5. Paragraph most likely to backfire with meta-reviewer?
    6. Minimal grounded fixes only. Do NOT invent evidence.

    Verdict: safe to submit / needs revision
```

*For manual:* use `mcp__manual_review__review` with the same prompt and the identity-bearing config from the Reviewer Calling Convention above (`executor_model` + `require_reviewer_model: true`).

**Iterations.** Run the base round on the full response/revision artifact set. Then run focused follow-up rounds on each `reviewer_priority: pivotal` response or revised-manuscript change, terminating when the reviewer returns no new substantive issues. Hard cap at 5 rounds total. Save each round to `rebuttal/MCP_STRESS_TEST_round<N>.md`; the highest round number represents the final state. If any hard safety blocker remains → revise before finalizing.

Each external-model call has a 40-minute maximum wait, with no overall reviewer-wait cap. On timeout or backend unavailability, record `REVIEW_UNAVAILABLE`, do not requeue the same review, and perform the Phase 5 checks locally. Report that external review did not finish; never call it a pass. This fallback does not waive a provenance, commitment, coverage, venue, or authorization blocker. See the linked protocol.

### Phase 7: Finalize

**Outputs depend on `VENUE_MODE`:**

**`single_document` mode when a text response is required** — produce two versions:

1. **`rebuttal/PASTE_READY.txt`** — exact submission-field source
   - Count the actual characters/words including any markup; fit the venue limit
   - Use plain text unless the verified field supports and legibly renders Markdown/LaTeX tables or other needed formatting
   - Ready to paste directly into the venue interface; no internal notes or extras

2. **`rebuttal/REBUTTAL_DRAFT_rich.md`** — extended version
   - Same structure but with **more detail**: fuller explanations, additional evidence, optional paragraphs
   - Marked with `[OPTIONAL — cut if over limit]` for sections that exceed the strict version
   - Author can read this to understand the full reasoning, then manually decide what to keep/cut/rewrite
   - Useful for follow-up rounds — the extra material is pre-written

**`per_reviewer_thread` mode when a text response is required** — produce one file per reviewer:

1. **`rebuttal/Reviewer_<ID>_response.md`** — one self-contained file per reviewer, ready to paste into the corresponding reviewer thread using that field's verified formatting syntax
2. **`rebuttal/SETUP_METRICS_BLOCK.md`** — optional canonical setup/metrics text when reused across reviewer files
3. **`rebuttal/SUPPLEMENTARY_FIG_PDF/`** (optional) — when the venue does not allow PDF revision but permits supplementary figure links, generate a venue-compliant PDF. Follow the venue's actual anonymity policy; do not hard-code a hosting platform or typesetting style.

**`revised_manuscript` or `combined` mode** — produce the newly compiled paper PDF from the project's manuscript source, a record of the reviewer-visible submitted baseline, and an issue-linked `REVISION_PLAN.md` distinguishing completed edits from future commitments. Validate the revised PDF under Phase 5 and the linked protocol. In revised-manuscript-only mode do not fabricate a paste-ready text artifact.

**All selected modes:**

4. Update `rebuttal/REBUTTAL_STATE.md`
5. Refresh `rebuttal/REVISION_PLAN.md` so the overall checklist matches the final draft (add items, mark `already_done` as checked, carry forward any `pending` items)
6. Present to user:
   - For a `single_document` text response: `PASTE_READY.txt` character count vs venue limit; `REBUTTAL_DRAFT_rich.md` for review
   - For `per_reviewer_thread` text responses: list of per-reviewer files with word counts; `SETUP_METRICS_BLOCK.md` if used; supplementary PDF if generated
   - For a revised manuscript: the actual revised PDF, permitted submission channel, format/page check, and issue-linked change summary
   - `REVISION_PLAN.md` checklist — counts of pending / approved / deferred
   - Remaining risks + lines needing manual approval

### Phase 7.25: Optional HTML preview before publication

If the selected text-response mode includes `rebuttal/REBUTTAL_DRAFT_rich.md` and `RENDER_HTML = true`, render that finalized detailed draft before publishing the corresponding response:

```
/render-html "rebuttal/REBUTTAL_DRAFT_rich.md"
```

This uses the full review gate for the rich HTML view; it does not render the character-counted `PASTE_READY.txt` or a revised paper PDF. The local HTML view does not verify the submission system's Markdown/LaTeX rendering; inspect the actual response preview separately under the linked protocol. Record an unavailable or timed-out reviewer under the 40-minute per-call rule. A render failure is non-blocking: keep the actual text response and/or revised PDF as canonical outputs, and do not claim HTML or its external review passed. Skip this phase when no rich draft exists or `RENDER_HTML = false`.

### Phase 7.5: Authorized publication

The skill can publish a response and/or revised PDF only when the venue permits the artifact, the user has authorized submission for this specific paper, and an authorized submission-system UI tool is available. Otherwise provide the exact ready artifact and user handoff; do not claim it was posted. Follow the linked protocol for previewing form answers, the placeholder-free fallback, at most five initial-window publication rounds across the entire response set, the final receipt at least 20 minutes before the deadline where feasible, and post-publication verification. Drafting authorization alone is not submission authorization. If the venue permits only one publication, wait for the user's confirmation before posting.

### Phase 8: Follow-Up Rounds

When new reviewer comments arrive:

1. Append verbatim to `rebuttal/FOLLOWUP_LOG.md`
2. Link to existing issues or create new ones
3. Draft **delta reply only** (not full rewrite)
4. Update `rebuttal/REVISION_PLAN.md` in place — add any new checklist items introduced by the follow-up, tick off items the author has already completed, and keep existing items' status current
5. Re-run safety lints
6. Use the appropriate reply tool for continuity if useful (per Reviewer Calling Convention)
7. Rules: escalate technically not rhetorically; concede if reviewer is correct; stop arguing if reviewer is immovable and no new evidence exists
8. Count follow-up publication rounds separately from the five initial-window rounds; show the delta reply to the user before posting it under the paper's follow-up authorization. If a rich draft changed, repeat the optional Phase 7.25 preview before posting the follow-up.

## Key Rules

- **Large file handling**: If Write fails, retry with Bash heredoc silently.
- **Never fabricate.** No invented evidence, numbers, derivations, citations, or links.
- **Never overpromise.** Only promise what user explicitly approved.
- **Full coverage.** Every reviewer concern tracked and accounted for.
- **Preserve raw records.** Reviews and MCP outputs stored verbatim.
- **Structure follows `VENUE_MODE`.** `single_document` → global opener with shared concerns + per-reviewer numbered detail. `per_reviewer_thread` → no global opener; each reviewer file is self-contained.
- **Answer friendly reviewers too.** Reinforce supportive framing.
- **Meta-reviewer closing.** Summarize resolved/remaining/why accept.
- **Evidence > rhetoric.** Derivations and numbers over prose.
- **Concede selectively.** Narrow honest concessions > broad denials.
- **Don't waste space on unwinnable arguments.** Answer once, move on.
- **Respect the limit.** Character budget is a hard constraint.
- **Resume cleanly.** Continue from REBUTTAL_STATE.md on rerun.
- **Anti-hallucination citations.** Any reference added must go through DBLP → CrossRef → [VERIFY].

## Review Tracing

After each reviewer call (`mcp__codex__codex`, `mcp__codex__codex-reply`, `mcp__manual_review__review`, or `mcp__manual_review__review_reply`), save the trace following `shared-references/review-tracing.md` (Policy C — forensic; never silently skip). Use `save_trace.sh` (resolved per the chain in `shared-references/integration-contract.md` §2) or write files directly to `.aris/traces/<skill>/<date>_run<NN>/`. Respect the `--- trace:` parameter (default: `full`).

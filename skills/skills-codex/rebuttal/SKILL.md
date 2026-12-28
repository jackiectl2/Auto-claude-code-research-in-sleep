---
name: rebuttal
description: "Workflow 4: Submission rebuttal and revision pipeline. Parses external reviews, enforces coverage and grounding, drafts venue-compliant author responses or revised manuscripts, and manages follow-up rounds. Use for rebuttal, author response, major/minor revision, or replying to external reviewers."
argument-hint: "[paper-path-or-review-bundle]"
allowed-tools: Bash(*), Read, Grep, Glob, Write, Edit, Skill, WebSearch, WebFetch, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Workflow 4: Rebuttal

> **Paper reviewer profile:** Resolve Codex stress tests, improvements and audits with `--profile paper` (new projects use `gpt-6-sol` + `xhigh`). Carry the project route into child skills.
> **Before each reviewer slot**, follow [Selectable Reviewers](../shared-references/reviewer-backends.md):
> resolve invocation → `.aris/reviewer.json` → Codex default (fresh codex exec)
> with `reviewer_route.py` through the canonical helper resolver, preserving this
> slot's tier, fresh contexts, source/image inputs and deterministic gates.
> Codex examples/pins below apply only to `backend=codex`; other routes use their
> own first-call/reply contract. Save the route and actual returned identity;
> unavailable selections are `REVIEW_UNAVAILABLE`. Classify acceptance from actual
> families/completion/scope. Forward invocation reviewer/model/effort overrides
> to reviewer-bearing children. Generation workers are unchanged.


Prepare and maintain a grounded, venue-compliant rebuttal for: **$ARGUMENTS**

At Phase 0, read the shared [Author response and revision protocol](references/author-response-protocol.md). If the project root contains `REBUTTAL-PREFERENCES.md`, read that optional project policy too. Without it, use the generic skill and the project's existing instructions; do not assume personal preferences. Resume existing `REBUTTAL_STATE.md` and preserve this Codex skill's reviewer routing.

## Scope

This skill is optimized for:
- **venue-limited text responses** and per-reviewer threads
- **venue-authorized revised manuscripts**, including major/minor revision and combined response-plus-revised-PDF workflows
- **multiple reviewers**
- **follow-up rounds** after the initial rebuttal
- safe drafting with **no fabrication**, **no overpromise**, and **full issue coverage**

This skill does **not**:
- generate new theorem claims automatically
- assume new experiments, a revised PDF, or system publication are permitted without checking the venue and this paper's authorization

Verified project results, user-confirmed derivations, and approved commitments can be incorporated with recorded provenance. Authorized evidence sprints and publication follow the shared protocol.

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
- **DELIVERABLE_MODE = `venue_verified`** — Determine `text_response`, `revised_manuscript`, or `combined` from the actual venue process.
- **VENUE_MODE = `venue_verified`** — For text responses, determine one shared document or independent per-reviewer threads from the official interface before drafting.
- **REVIEWER_MODEL = `gpt-6-sol`** — Used via Codex CLI for internal stress-testing.
- **REVIEWER_BACKEND = `codex`** — Default: Codex xhigh stress tester. Use `--reviewer: oracle-pro` only when explicitly requested. If the selected backend is unavailable or times out, record `REVIEW_UNAVAILABLE` and perform the generic self-check fallback under the applicable wait rule; do not silently switch backends or repeatedly queue the same review. See `../shared-references/reviewer-routing.md`.
- **MAX_INTERNAL_DRAFT_ROUNDS = 2** — draft → lint → revise.
- **MAX_STRESS_TEST_ROUNDS = 1** — One Codex CLI critique round.
- **MAX_FOLLOWUP_ROUNDS = 3** — per reviewer thread.
- **AUTO_EXPERIMENT = false** — Generic fallback. At Phase 0, set this to `true` only when the venue permits new results and the current request or optional project policy authorizes the work and resources. Otherwise present evidence gaps without running jobs.
- **QUICK_MODE = false** — When `true`, only run Phase 0-3 (parse reviews, atomize concerns, build strategy). Outputs `ISSUE_BOARD.md` + `STRATEGY_PLAN.md` and stops — no drafting, no stress test. Useful for quickly understanding what reviewers want before deciding how to respond.
- **REBUTTAL_DIR = `rebuttal/`**
- **RENDER_HTML = true** — When `true` (default) and the current deliverable includes `rebuttal/REBUTTAL_DRAFT_rich.md`, render that current draft before the corresponding publication via `/render-html`. Uses the existing full review gate. The exact submission-field source `PASTE_READY.txt` and revised paper PDF are not rendered to HTML. Set `false` to skip. Rendering failures remain non-blocking.

> Override: `/rebuttal "paper/" — venue: NeurIPS, character limit: 5000`

## Required Inputs

1. **Paper source** — PDF, LaTeX directory, or narrative summary for a text response; a revised-manuscript mode additionally requires editable source and a reproducible build path to the PDF
2. **Raw reviews** — pasted text, markdown, or PDF with reviewer IDs
3. **Venue rules** — current response/revised-paper limits, permitted text/PDF deliverables, reviewer-thread structure, and interaction/editability rules
4. **Current stage** — initial rebuttal or follow-up round

If these are not supplied, first inspect project records and accessible official venue sources. Mark unresolved rules explicitly and ask when one blocks the next action; do not infer rules from the ICML default.
If a revised PDF is venue-permitted but editable manuscript source or its build path is unavailable, stop the PDF revision and ask for it; continue independent text-response work where permitted. Never claim that edits to a Markdown draft produced a revised paper PDF.

## Safety Model

Three hard gates — if any fails, do NOT finalize:

1. **Provenance gate** — every factual statement maps to: `paper`, `review`, `verified_project_result`, `user_confirmed_result`, `user_confirmed_derivation`, or `future_work`. New results require raw-output verification before tagging `verified_project_result`. No source = blocked.
2. **Commitment gate** — every promise maps to: `already_done`, `approved_for_rebuttal`, or `future_work_only`. Not approved = blocked.
3. **Coverage gate** — every reviewer concern ends in: `answered`, `deferred_intentionally`, or `needs_user_input`. No issue disappears.

## Workflow

### Phase 0: Resume or Initialize

1. Read the shared generic protocol and available project entrance/status/compute files. If `REBUTTAL-PREFERENCES.md` exists at the project root, read and apply it. Use recorded resource limits unless the user's current instruction or applicable project policy changes them.
2. If `rebuttal/REBUTTAL_STATE.md` exists → resume from recorded phase; otherwise → create `rebuttal/` and initialize needed documents.
3. Load the reviewer-visible submitted PDF, reviews, official venue rules, verified evidence, and this paper's submission authorization. Select `DELIVERABLE_MODE` before drafting or revising the manuscript.

### Phase 1: Validate Inputs and Normalize Reviews

1. Verify the live interface, official messages, and CFP/author instructions where accessible; record sources, unknowns, response visibility, reviewer dialogue, and editability in `rebuttal/VENUE-RULES.md`.
2. Normalize all reviewer text into `rebuttal/REVIEWS_RAW.md` (verbatim)
3. Identify and preserve the exact submitted PDF seen by reviewers; record metadata and deliverable mode in `rebuttal/REBUTTAL_STATE.md`.
4. If a rule needed for the next action remains ambiguous, pause that action and ask.

### Phase 2: Atomize and Classify Reviewer Concerns

Create `rebuttal/ISSUE_BOARD.md`.

For **every** atomic concern, without a top-three cutoff:
- `issue_id` (e.g., R1-C2)
- `reviewer`, `round`, `raw_anchor` (short quote)
- `issue_type`: assumptions / theorem_rigor / novelty / empirical_support / baseline_comparison / complexity / practical_significance / clarity / reproducibility / other
- `severity`: critical / major / minor
- `reviewer_stance`: positive / swing / negative / unknown
- `response_mode`: direct_clarification / grounded_evidence / nearest_work_delta / assumption_hierarchy / narrow_concession / future_work_boundary
- `status`: open / answered / deferred / needs_user_input

### Phase 3: Build Strategy Plan

Create `rebuttal/STRATEGY_PLAN.md`.

1. Identify 2-4 **global themes** resolving shared concerns
2. Choose **response mode** per issue
3. When a text response is required, build its character/word budget. Apply the separate venue page/format limits to a revised manuscript.
4. Identify **blocked claims** (ungrounded or unapproved)
5. Rank issues by decision impact, response feasibility, remaining time, and available resources. Present the strategy at a useful level of detail, including any additional reporting requirements in the optional project preference; do not fabricate an acceptance probability.
6. If unresolved blockers → pause and present to user

**QUICK_MODE exit**: If `QUICK_MODE = true`, stop here. Present `ISSUE_BOARD.md` + `STRATEGY_PLAN.md` to the user and summarize: how many issues per reviewer, shared vs unique concerns, recommended priorities, and evidence gaps. The user can then decide to continue with full rebuttal (`/rebuttal — quick mode: false`) or write manually.

### Phase 3.5: Evidence Sprint (when AUTO_EXPERIMENT = true)

**Skip entirely if `AUTO_EXPERIMENT` is `false` — instead, pause and present the evidence gaps to the user.**

If the strategy plan identifies issues that require new empirical evidence (tagged `response_mode: grounded_evidence` with `evidence_source: needs_experiment`):

1. Generate a mini experiment plan from the reviewer concerns and show it to the user before submitting jobs:
   - What to run (ablation, baseline comparison, scale-up, condition check)
   - Success criterion (what result would satisfy the reviewer)
   - Estimated CPU/GPU hours, elapsed time, chance of finishing before the deadline, and any actual paid cost

2. If the venue permits new results and the current request or project policy authorizes the needed resources, invoke `/experiment-bridge` with the mini plan under that authorization:
   ```
   /experiment-bridge "rebuttal/REBUTTAL_EXPERIMENT_PLAN.md"
   ```

3. Wait for results, then update `ISSUE_BOARD.md`:
   - Tag completed experiments as `verified_project_result` only after script-based checks against raw output
   - Update evidence source for relevant issue cards

4. If experiments fail or are inconclusive:
   - Switch response mode to `narrow_concession` or `future_work_boundary`
   - Do NOT fabricate positive results

5. Save experiment results to `rebuttal/REBUTTAL_EXPERIMENTS.md` for provenance tracking.

**Time guard**: A result that cannot finish before the response deadline must not be promised or included in that response. It may continue for a permitted later revision under the current compute authorization.

### Phase 4: Draft Initial Rebuttal

If the deliverable includes a text response, create `rebuttal/REBUTTAL_DRAFT_v1.md` in single-document mode or self-contained `Reviewer_<ID>_response.md` files in per-reviewer-thread mode. If the venue permits a revised manuscript and editable source plus its build path are available, edit that source and compile a new PDF under the shared protocol, preserving the submitted PDF and mapping paper edits to `REVISION_PLAN.md`. In revised-manuscript-only mode, do not create placeholder response text.

Single-document text-response structure:
1. **Short opener** — thank reviewers + 2-4 global resolutions
2. **Per-reviewer numbered responses** — answer → evidence → implication
3. **Short closing** — resolved / remaining / acceptance case

For independent reviewer threads, give each reviewer a self-contained answer with no references that require reading another thread; skip the global opener and closing. Follow the venue's actual format.

Default reply pattern per issue: direct answer → enough relevant, grounded evidence to resolve the concern → precise implication or authorized manuscript change. Do not impose a fixed sentence or evidence count.

Heuristics from 5 successful rebuttals:
- Evidence > assertion
- Global narrative first, per-reviewer detail second
- Concrete numbers for counter-intuitive points
- Name closest prior work + exact delta for novelty disputes
- Concede narrowly when reviewer is right
- For theory: separate core vs technical assumptions
- Answer friendly reviewers too

Hard rules:
- NEVER invent experiments, numbers, derivations, citations, or links
- NEVER promise what user hasn't approved
- If no strong evidence exists, say less not more

Only for a single-document text response, generate `rebuttal/PASTE_READY.txt` (the exact venue-field source, with its actual markup if supported, and an exact character count). A per-reviewer-thread response uses each self-contained reviewer file as its paste target. A revised-manuscript-only mode validates its PDF instead.

Also generate `rebuttal/REVISION_PLAN.md` — the **overall revision checklist**.

This document is the single source of truth for every paper revision promised in the response or implemented in a venue-permitted revised manuscript. It keeps follow-through and the Phase 5 commitment gate tied to actual artifacts.

Structure:

1. **Header**
   - Paper title, venue, applicable response and/or revised-paper limits, rebuttal round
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
3. **Commitment** — promises are approved, each paper-edit promise maps to `REVISION_PLAN.md`, and the plan agrees with any actual revised manuscript
4. **Tone** — flag aggressive/submissive/evasive phrases
5. **Consistency** — no contradictions across reviewer replies
6. **Limit** — exact text-field character/word count and/or revised-PDF page/format limits as applicable; compress without dropping critical answers or necessary evidence
7. **Revision fidelity** — when a revised PDF is permitted, compile the actual source and compare its claims, numbers, section references, anonymity, and metadata with the response and `REVISION_PLAN.md`.

### Phase 6: Codex Reviewer Stress Test

> Resolve this reviewer slot first; the following is the `backend=codex` example.

```
codex exec:
  model: gpt-6-sol
  reasoning_effort: xhigh
  message: |
    Stress-test this response/revision set:
    [raw reviews + issue board + response draft and/or revised PDF + venue rules]

    1. Unanswered or weakly answered concerns?
    2. Unsupported factual statements?
    3. Risky or unapproved promises?
    4. Tone problems?
    5. Paragraph most likely to backfire with meta-reviewer?
    6. Minimal grounded fixes only. Do NOT invent evidence.

    Verdict: safe to submit / needs revision
```

Save full response to `rebuttal/MCP_STRESS_TEST.md`. If hard safety blocker → revise before finalizing.

Use the reviewer backend's wait rule and any applicable project preference. On timeout or backend unavailability, record the attempted backend, actual model if known, elapsed time, and `REVIEW_UNAVAILABLE`; do not repeatedly queue the same review. Perform Phase 5 checks locally and report that external review did not finish, never that it passed. Factual, venue, and authorization blockers remain blocking.

### Phase 7: Finalize the venue-permitted deliverables

For a single-document text response, produce **two outputs** for different purposes:

1. **`rebuttal/PASTE_READY.txt`** — exact submission-field source
   - Count the actual characters/words including any markup; fit the venue limit
   - Use plain text unless the verified field supports and legibly renders Markdown/LaTeX tables or other needed formatting
   - Ready to paste into the verified venue field; no internal notes or extras

2. **`rebuttal/REBUTTAL_DRAFT_rich.md`** — the extended version
   - Same structure but with **more detail**: fuller explanations, additional evidence, optional paragraphs
   - Marked with `[OPTIONAL — cut if over limit]` for sections that exceed the strict version
   - Author can read this to understand the full reasoning, then manually decide what to keep/cut/rewrite
   - Useful for follow-up rounds — the extra material is pre-written

For per-reviewer-thread text responses, finalize one self-contained `Reviewer_<ID>_response.md` for each reviewer, using that field's verified formatting syntax and its own word/character count. If revised-manuscript or combined mode is permitted, produce the newly compiled paper PDF and issue-linked change summary; keep the submitted baseline intact. Do not fabricate paste-ready text for a revised-manuscript-only venue.

Then:
3. Update `rebuttal/REBUTTAL_STATE.md`.
4. Refresh `rebuttal/REVISION_PLAN.md` so its statuses match the final response and/or revised PDF.
5. Present to user:
   - The exact response text/files and their limits, when applicable
   - The actual revised PDF, format/page check, and change summary, when applicable
   - `REVISION_PLAN.md` checklist — counts of pending / approved / deferred
   - Remaining risks + lines needing manual approval

If `RENDER_HTML = true` and the **current** deliverable includes `rebuttal/REBUTTAL_DRAFT_rich.md`, run `/render-html "rebuttal/REBUTTAL_DRAFT_rich.md"` after finalizing that draft and **before** any Phase 7.5 publication. It uses the existing full review gate; do not render `PASTE_READY.txt` or the revised paper PDF to HTML. Local HTML does not verify the submission system's Markdown/LaTeX rendering; inspect the actual response preview separately under the shared protocol. A render failure is non-blocking: log it and keep the venue-permitted response/PDF as the canonical outputs. Apply the same ordering to a changed rich draft during follow-up.

### Phase 7.5: Authorized publication

Publish response text and/or the revised PDF only if the venue permits those artifacts, the user authorized submission for this paper, and an authorized UI tool is actually available. Follow the shared protocol for submission preview and reopening the system to verify the visible result, plus any publication-round or deadline target in an optional project preference. Drafting permission alone is insufficient; if only one publication is allowed, wait for the user's confirmation. If no suitable UI tool exists or a permission check blocks it, provide ready artifacts and the user-facing steps; do not bypass access through raw requests or credentials.

### Phase 8: Follow-Up Rounds

When new reviewer comments arrive:

1. Append verbatim to `rebuttal/FOLLOWUP_LOG.md`
2. Link to existing issues or create new ones
3. Draft **delta reply only** (not full rewrite)
4. Update `rebuttal/REVISION_PLAN.md` in place — add any new checklist items introduced by the follow-up, tick off items the author has already completed, and keep existing items' status current
5. Re-run safety lints
6. For a follow-up, use `codex exec resume` with the same thread and resolved profile
7. Rules: escalate technically not rhetorically; concede if reviewer is correct; stop arguing if reviewer is immovable and no new evidence exists
8. Apply any optional project preference for follow-up publication counting and user preview; post only under this paper's follow-up authorization.

## Key Rules

- **Large file handling**: If Write fails, retry with Bash heredoc silently.
- **Never fabricate.** No invented evidence, numbers, derivations, citations, or links.
- **Never overpromise.** Only promise what user explicitly approved.
- **Full coverage.** Every reviewer concern tracked and accounted for.
- **Preserve raw records.** Reviews and MCP outputs stored verbatim.
- **Venue-specific response structure.** A shared opener belongs in single-document mode; independent reviewer threads remain self-contained.
- **Answer friendly reviewers too.** Reinforce supportive framing.
- **Meta-reviewer closing.** Summarize resolved/remaining/why accept.
- **Evidence > rhetoric.** Derivations and numbers over prose.
- **Concede selectively.** Narrow honest concessions > broad denials.
- **Don't waste space on unwinnable arguments.** Answer once, move on.
- **Respect the limit.** Applicable text-field and revised-paper limits are hard constraints.
- **Resume cleanly.** Continue from REBUTTAL_STATE.md on rerun.
- **Anti-hallucination citations.** Any reference added must go through DBLP → CrossRef → [VERIFY].

## Review Tracing

After each `codex exec` or `codex exec resume` reviewer call, save the trace following `../shared-references/review-tracing.md`. Write files directly to `.aris/traces/rebuttal/<date>_run<NN>/`. Respect the `--- trace:` parameter when present (default: `full`).

# Reviewer Routing

> **Lazy-loading rule:** Read only the section for the active resolved reviewer backend; skip inactive Oracle, Copilot, Grok, Antigravity, or manual branches unless selected or falling back.

## Default Reviewer Contract

Resolve invocation directives, `.aris/reviewer.json`, then the host default via
[reviewer-backends.md](reviewer-backends.md). That shared contract governs the
selectable routes and their session/completion rules. The default below applies
when no override is selected.

New project research and paper reviews request `gpt-6-sol` + `xhigh`, including deep audits. The host defaults below fill only unset or `aris-default` fields.

- executor: current Codex main agent
- reviewer: independent Codex CLI reviewer, model `gpt-6-astra` (GPT-6-Astra)
- reasoning effort: **two tiers** (since 2026-07-10; `ultra`/`max` need codex-cli ≥ 0.144.1) —
  **deep-audit** skills use `ultra` (`proof-checker`, `kill-argument` core threads, `research-review`,
  `experiment-audit`, `paper-claim-audit`, `result-to-claim`, `meta-apply`); **every other**
  reviewer call uses `xhigh` (multi-round loops and per-item fan-outs stay `xhigh` — a
  follow-up `codex exec resume` keeps the model and effort, and per-item `ultra` multiplies cost)
- round 1: `codex exec` with ChatGPT login
- follow-up rounds: `codex exec resume THREAD`, matching project and read-only settings

This is the base default for `skills/skills-codex/`. No ARIS `— effort:` level or unrelated parameter changes the tier (ARIS `— effort: max` ≠ `reasoning_effort: max` — pipeline workload vs reviewer reasoning are different axes).

**Capability fallback (first unpinned fresh CLI call of each tier only):** if `codex exec` errors explicitly on the effort enum (older codex-cli — applies only to the deep tier's `ultra`; `xhigh` predates 0.144.1), retry `reasoning_effort: xhigh`; if it errors explicitly on the model being unknown/unavailable to this account, retry `model: gpt-6.1-sol` + `xhigh`, then `model: gpt-6-sol` + `xhigh`, then `model: gpt-5.5` + `xhigh`. When a complete host model list is available, skip every unlisted model in this fallback chain, including `gpt-6.1-sol`; without a complete host model list, use the same explicit capability-error test. Any GPT-to-GPT model change here remains same-family provisional, never accepted. NEVER downgrade on timeout / rate-limit / auth / transport / server / context-length errors (risk of double-running). Only explicit project/user routes may use `high`. Never auto-substitute a pinned model/effort or switch to a paid API. Do not run a host-default review below `xhigh`; if no allowed pair works, report `REVIEW_UNAVAILABLE` — never substitute the executor's own judgment.

> ⚠️ **Same-family by default — provisional, never accepted.** The executor here
> is Codex (GPT family) and the reviewer is a fresh Codex agent from the same
> family. Its substantive PASS/WARN/FAIL may drive revisions, terminate a loop,
> and advance a resumable phase, but every positive result records:
>
> ```yaml
> review_independence: same-family
> acceptance_status: provisional
> ```
>
> It must never be described as cross-model acceptance. To select another
> reviewer, use the complete pack's `antigravity`, `grok`, or `claude-code` route
> under [reviewer-backends.md](reviewer-backends.md); a partial overlay is not
> required. Acceptance still requires a completed, in-scope, positive review
> with known different actual model families. A deterministic verifier can
> accept only what it actually checks. `oracle-pro` is GPT family, so it remains
> provisional for a Codex executor.

## Selectable external reviewers

An explicit Gemini Journal Reviewer assignment uses `--profile journal`
(`gemini-4-neon-xhigh` / `xhigh`). Ordinary reviews use the defaults below.

The complete Codex pack supports `— reviewer: antigravity` (alias `gemini`),
`grok`, and `claude-code` (aliases `claude` and `claude-review`), selected once
per review session by invocation → project configuration → host default.
[reviewer-backends.md](reviewer-backends.md) defines first-call/reply parameters,
actual model/effort evidence, success checks and the local resolver. Antigravity
and Grok use their own saved thread ids; local Claude Code replies repeat
cwd/tools and any explicit model override. They do not use native Codex ids.

These are formal reviewer routes at existing review steps. They preserve the
review task, primary evidence, fresh-context requirements and verdict schema.
Antigravity defaults to `gemini-4-neon-high` / `high`, Grok to `grok-4.7` /
`xhigh`, and Claude Code uses the CLI's configured provider without an effort
argument. Antigravity can return Claude; Claude Code can return DeepSeek.
Derive families from actual returned model identities, not route names.
Completed same-family positive review remains provisional; known cross-family
positive review can be accepted only after successful completion within the
required scope. Unknown identity, errors and incomplete scope remain
unavailable/provisional. A trace classification does not replace the skill's
substantive audit or submission gate.

The old partial overlays remain for existing installations and receive no new
workflow features. Their installation does not automatically confer acceptance.
The legacy `agy` route still means **gemini-review MCP**, not the separate
Antigravity MCP. Preserve the legacy Oracle and main-pack Copilot contracts below.

## Default Pattern

These examples apply when the resolved backend is `codex`. Other selections use
their transport parameters from [reviewer-backends.md](reviewer-backends.md).

Follow [the direct CLI contract](reviewer-backends.md#direct-codex-cli).
Use the project wrapper when installed. Give every independent review its
own fresh process and trace. Reserve ephemeral calls for one-shot tasks.
For multi-round reviews, start a persistent thread and record its successful
thread ID. Pass that exact ID on each reply along with the original cwd,
read-only sandbox, model and effort. Never send concurrent replies to a
single thread or use `--last`. Unavailable ChatGPT login, quota issues,
or CLI failures cannot trigger a paid API fallback.

## Oracle Pro Override

When invocation or project selection resolves to `oracle-pro`, switch only the reviewer route:

- default reviewer remains Codex at the call's declared tier (deep-audit: ultra / regular: xhigh) if no invocation or project override is selected
- `oracle-pro` is optional, not the base default

Routing rule:

```text
If the resolved backend is codex:
  use codex exec / codex exec resume with the Codex reviewer at the call's declared tier

If reviewer=oracle-pro:
  check Oracle MCP availability
  if available:
    call mcp__oracle__consult with model gpt-5.5-pro
  if unavailable:
    print a clear warning
    fall back to the default Codex reviewer at the call's declared tier
```

## Invariants

- Base skills do not use the legacy Codex MCP thread path as the default reviewer route.
- Reviewer independence still applies: pass file paths and task framing, not executor summaries.
- Reviewer selection changes only the review transport; executor semantics and
  the skill's evidence/verdict requirements stay in force. Legacy overlays are
  retained for existing installations, not required for new route selection.
- Every per-call trace and audit artifact records `review_independence` and
  `acceptance_status`; missing metadata is treated as provisional.
- When the selected route is `codex`, if `codex exec` is unavailable or fails, emit `BLOCKED` /
  `REVIEW_UNAVAILABLE`; never fabricate a provisional PASS.
- Do not wrap verdict-bearing skills in `/loop`, cron, or wall-clock retries.
  Schedule only external-world waits, then invoke the reviewer once after the
  artifact changes. See `external-cadence.md`.
- Browser-based Oracle review is acceptable for one-shot stress tests, not ideal for tight multi-round loops.

## Copilot CLI reviewer behavior in the main skill set

After invocation/project selection, the main
`skills/shared-references/reviewer-routing.md` defaults `/auto-review-loop` to Copilot CLI's native complementary `rubber-duck`
subagent when a host-session marker binds. Its stop gate requires revalidated
native lifecycle/model/response evidence and a known cross-family pair. The
older `--reviewer: copilot` custom-agent subprocess remains an explicit
compatibility drive mode and still needs a Codex/manual finalizer.

**This routing applies to the main skills at `skills/`, not this Codex-mirror
pack.** Here the Codex reviewer uses direct CLI calls. See the main
[`reviewer-routing.md`](../../../skills/shared-references/reviewer-routing.md#copilot-cli-native-rubber-duck-default-for-auto-review-loop)
for the Copilot contract.

## Skills That Commonly Benefit From `oracle-pro`

- `research-review`
- `auto-review-loop`
- `experiment-audit`
- `proof-checker`
- `rebuttal`
- `idea-creator`
- `research-lit`

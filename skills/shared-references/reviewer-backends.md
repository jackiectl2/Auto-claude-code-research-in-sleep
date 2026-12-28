# Selectable Reviewers

The complete Claude Code and Codex skill packs share this selection contract.
It changes the reviewer transport at an existing review step, preserving the
step's prompt, evidence, fresh-context requirements, rebuttal, and verdict schema.
Generation workers and the main executor do not change.

## Select once, preserve the session

Selection order is **this invocation → project configuration → host default**.
Use `— reviewer: <backend>` with optional `reviewer model:` and `reviewer effort:`
directives. The project file is `.aris/reviewer.json`, for example:

```json
{"backend": "antigravity"}
```

Use `gemini-4-neon-high` / `high` for ordinary Gemini reviews, including paper
reviews and the deep tier. When explicitly assigned the **Journal Reviewer**
role, pass `--profile journal` to `reviewer_route.py` for
`gemini-4-neon-xhigh` / `xhigh` and preserve that role on handoff. A journal
venue alone does not change unrelated review slots. Explicit model and effort
settings still take precedence. Keep writer settings separate.

For Codex the project model and effort normally come from the top level of
`.aris/reviewer.json`. Profiles `paper` and `idea_creator` inherit that pair and
may override individual fields. A project may additionally supply
`.aris/codex-cli-review.json` with `transport: exec`, `max_parallel` and named
`profiles`. When a project selects `literature`, `brainstorm_primary`,
`brainstorm_secondary`, `triage`, `discovery`, `forensics` or `final`, pass the
same `--profile NAME` to the resolver and runner. These phase profiles require
their own explicit model and effort in that file. Preserve earlier projects'
top-level and paper/idea settings when no phase profile is selected. Explicit
invocation overrides take priority over the selected profile.

New ARIS projects use `gpt-6-sol` + `xhigh` for Codex research and paper
reviews, including deep audits, rebuttal stress tests and resubmission.
Use `--profile research` for experiments and the research loop, and
`--profile paper` for manuscript reviews, rebuttal and resubmission.
Keep the dedicated discovery, forensics and final profiles intact. Tier
defaults below only fill unset fields or an explicit `aris-default`.

Supported routes:

| Backend | Transport and default pair |
|---|---|
| `codex` | Direct `codex exec` on every host using ChatGPT login. `gpt-6-astra`, deep tier `ultra`, regular tier `xhigh`. |
| `antigravity` / `gemini` | Antigravity MCP; `gemini-4-neon-high` / `high`. To use its Claude option, explicitly select e.g. `claude-opus-5-5-high` / `high`. |
| `grok` | Grok MCP; `grok-4.7` / `xhigh`. |
| `claude-code` / `claude` / `claude-review` | Local Claude Code through `claude-review` MCP. No model or effort override by default; it uses the CLI's configured provider and effort, which can be a non-Anthropic provider. Explicit effort supports `low`, `medium`, `high`, `xhigh`, and `max`. |

The aliases identify a transport, not proof of a model family. Always record the
returned model. `agy` remains the older **gemini-review** route; it is not an
alias for the separate Antigravity MCP. Existing `oracle-pro`, `manual`,
`copilot`, and `copilot-native` contracts remain in `reviewer-routing.md`.

Resolve `tools/reviewer_route.py` through `integration-contract.md` §2. It is a
local parser, not an MCP client; it never launches a review or changes settings.
Pass the actual host and the skill's existing tier, plus only the directives
the user supplied. For example, an explicit Gemini review in the Codex host:

```bash
python3 "$REVIEWER_ROUTE" --project "$PWD" --host codex --tier deep \
  --reviewer antigravity --model gemini-4-neon-high --effort high
```

Without an override, Claude Code and Codex both use direct CLI review. In the main pack's Copilot auto-review loop, apply the existing host
marker protocol before supplying `copilot-native` as the host default; explicit
or project selection takes precedence over that default. Do not probe Copilot
when a different reviewer was already selected.

An inline backend override to a different provider discards that provider's
project model/effort. An override to the same backend may inherit those fields.
`reviewer effort` is separate from ARIS workflow `effort`. The Claude Code bridge
passes an explicit reviewer effort as `claude --effort`; omit it to retain the
CLI's configured default. Claude result JSON does not report actual effort, so
the request must not be labeled as provider-returned effort evidence.
Configuration errors or an unavailable selected backend are
`REVIEW_UNAVAILABLE` for the new MCP routes; do not silently switch providers.
Existing Codex capability fallback and legacy Oracle/Agy warning/fallback rules
remain in `reviewer-routing.md` and apply only to their own routes.

Save the resolved route alongside the review session id and working directory.
Forward an invocation override to child skills instead of silently resetting it
to their default. A resumed run uses its saved route; changing provider/model or
fixed session options starts a new review session. A step requiring a fresh
reviewer always starts a fresh session, even when another reviewer session exists.
The model/effort pins in a skill's Codex examples apply when `backend=codex`;
use the selected backend's contract below for other routes.

## First call and continuation

Treat `codex exec:` and `codex exec resume:` blocks as prompt templates, not shell commands.
For Codex, use the CLI contract below even when an older skill example names a
bridge or native reviewer. Preserve the actual task, independent inputs, named
profile and continuation requirement. Other providers retain their own tools.

| Route | First call | Continuation |
|---|---|---|
| Codex CLI | `codex exec` in a fresh context | `codex exec resume THREAD` using the recorded ID |
| Antigravity | `mcp__antigravity__antigravity`: prompt, explicit cwd, model, effort | `antigravity-reply`: **only** threadId and prompt |
| Grok | `mcp__grok__grok`: prompt, explicit cwd, model, effort; read-only sandbox and `read_file,grep,list_dir` | `grok-reply`: **only** threadId and prompt |
| Claude Code | `mcp__claude-review__review`: prompt, cwd, optional model and effort; `tools: Read,Grep,Glob` for file reviews, empty tools for prompt-only reviews | `review_reply`: threadId, prompt, and repeat cwd/tools and any explicit model/effort override |

### Direct Codex CLI

Resolve `transport=exec` on all hosts. Use a ChatGPT subscription login only.
No Codex MCP, native reviewer dispatch or HTTP/API fallback is part of this
route. A login failure, quota limit or unavailable required capability must
be reported. Never silently switch providers or reduce a pinned effort.

If the project supplies `CODEX-PARALLEL-REVIEW.md`, use its exact command
prefix and prompt directory for **every** Codex slot, including literature,
both brainstorming calls, ranking, novelty checks and follow-ups. The
project launcher may call the underlying runner internally. Do not replace
the launcher with a generic Python command or a direct CLI example.
Run each command on its own from the project root. Use separate parallel
tool calls for independent threads. Capture the returned path from stdout
without shell substitutions, pipelines or appended commands.

For a discovery review with follow-ups, follow the project's example with
`--skill research-review --profile discovery --tier deep --persistent`,
a distinct purpose and a project-approved prompt file. If permission is
denied, stop that dispatch, preserve existing results and report the block.
Do not use a different entry point or substitute another generator.

Check the exit status. Save the returned directory, read `response.md` and
record the `thread_id` from `meta.json`. For a reply, replace `--persistent`
with `--resume "$THREAD_ID"` and supply the follow-up purpose and prompt file.
Keep the original project, skill, profile, model, effort and search settings.
Omit both flags for self-contained one-shot work. A busy project or thread
returns 75 before dispatch. Coordinate the next free slot. Never send
simultaneous replies to a single thread. Pass explicit user overrides only
if the project launcher supports them. Report unsupported overrides instead
of silently discarding them or changing launchers.

If the project has no wrapper, use the local CLI directly. Set `MODEL` and
`EFFORT` from the resolved route. Use a fresh private `RUN_DIR` for each turn
and save the original prompt there. This Bash function runs from the project
root. Supply `oneshot`, `persistent` or `resume` as its first argument.

```bash
run_codex_review() (
  unset OPENAI_API_KEY CODEX_API_KEY CODEX_ACCESS_TOKEN OPENAI_BASE_URL LLM_REVIEW_FALLBACK_ENABLED
  login_status=$(codex login status 2>&1) || exit 2
  [[ "$login_status" == *"Logged in using ChatGPT"* ]] || exit 2
  unset login_status
  args=(--cd "$PWD" --sandbox read-only --no-read-memories)
  case "$1" in
    oneshot) args+=(--ephemeral) ;;
    persistent) ;;
    resume) [[ "$THREAD_ID" =~ ^[A-Za-z0-9][A-Za-z0-9_-]*$ ]] || exit 2
            args=(resume "$THREAD_ID" -c 'sandbox_mode="read-only"') ;;
    *) exit 2 ;;
  esac
  if [[ "${PROFILE:-}" == literature || "${LIVE_SEARCH:-}" == yes ]]; then
    args+=(--web-search live)
  fi
  codex exec "${args[@]}" --json --skip-git-repo-check -m "$MODEL" --effort "$EFFORT" \
    -c 'forced_login_method="chatgpt"' -c 'model_provider="openai"' - \
    < "$RUN_DIR/prompt.md" > "$RUN_DIR/events.jsonl" 2> "$RUN_DIR/stderr.txt"
)
```

Use only an explicitly saved successful persistent thread with matching settings.
Do not use `--last`. Hold an exclusive per-thread lock through each reply.
Use live search for independent literature retrieval and verify actual lookup
events when the task requires sources. Keep the full JSONL and final response.
Require zero exit, a matching `thread.started`, `turn.completed`, no failed turn,
and a nonempty final `agent_message`. Reject reported model or effort mismatches.
Keep requested and reported values separate. Missing identity evidence stays
unknown. Record each attempt with `review-tracing.md` and the actual CLI tool.
Transport success alone cannot accept a review.

### Other reviewer continuations

Antigravity and Grok replies retain the first call's cwd, model, effort and
review tools. Do not pass Claude's `tools` string to Antigravity, Codex `config`
to Grok, or native agent ids to an MCP. Keep each route's saved session id.

For a long Claude Code review, use `review_start` / `review_reply_start`, save
the **jobId**, and poll `review_status` until `done=true`. A queued/running job
is not a completed review; only its final payload supplies the conversation
id and response. Repeat cwd/tools and any explicit model/effort override when
starting a follow-up job.

Artifact-grounded reviews still give the reviewer primary file paths and ask it
to read them. Set cwd to a directory that contains the review inputs; do not
replace unreadable evidence with the executor's conclusions. The prompt may
include the original problem and author claims, clearly marked as claims.
For an existing prompt-only step, preserve its full source material.

For an optional wording check before publication, see the [Antigravity example using redacted inline text](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/blob/main/mcp-servers/antigravity-exec/README.md#outbound-text-review).

Image/PDF visual review is a separate capability: preserve the skill's actual
image inputs and verify that the selected tool can consume them. A text-only
bridge or a reviewer that never opened the images cannot complete a visual
review. Keep independent attack/defense sessions, per-item isolation, and
mandatory deterministic checks where the skill already requires them.
The same capability check applies to independent web/citation lookup or command
execution: the file-review defaults above do not grant those tools. If a slot
requires them and the selected bridge cannot provide them, record that slot as
unavailable/incomplete; a file-only opinion cannot satisfy that requirement.

## Completion, identity and acceptance

Save the complete raw response before interpreting it. Check transport success:
no MCP `isError`; Antigravity must report `status=SUCCESS`; Grok must report
`stopReason=end_turn`; Claude sync calls must return a nonempty successful review,
and async calls must reach `status=completed`. Timeout, cancellation, truncated
output, queued work, or an unavailable tool is not a reviewer verdict. Do not
automatically retry a dispatched paid call after an ambiguous failure.

Use actual returned `model`, effort and their source fields, never the requested
pair as substitute evidence. Claude's `modelSource=cli_model_usage` may report a
configured alias; preserve that source and do not claim independent server
identity verification. Claude's `requestedEffort` proves the CLI argument but
is not provider-returned actual-effort metadata; its actual effort remains null
when the result omits it. Antigravity's selected variant and Grok's session summary
likewise have specific evidence limits. Missing values remain unknown/null.

The current executor model also matters: Claude Code can run DeepSeek, and
Antigravity can run Claude. Compute families from model identities, not bridge
names. Known same-family review remains `same-family / provisional`, even when
adversarial. A completed, in-scope, positive review with known different families
can record `cross-family / accepted`; selecting a cross-family route alone
cannot do so. An unavailable or incomplete review never becomes a fabricated PASS.
Keep the substantive verdict separately, including negative findings.

For the three new MCP routes, auto-review loops call `review_gate.py` with the
canonical backend, score/verdict, actual executor/reviewer models, and
`--review-status ok --review-completed --review-scope-complete` **only after**
checking those facts. Missing identity/completion/scope gives `review_unavailable`;
a positive same-family review may stop the drive loop provisionally. Existing
Copilot native evidence and compatibility-finalizer obligations remain unchanged.

Trace every call using `review-tracing.md`. With `save_trace.sh`, record backend,
tool, requested model, reported model, actual effort and session id. Add
`--verdict`, `--review-completed`, and `--review-scope-complete` only when warranted;
add `--review-positive` only after the skill's own positive gate succeeds (for
auto-review loops, score >= 6 AND ready/almost). A verdict word alone is not
positivity;
failed calls use `--status error`. Acceptance in a trace does not replace a
skill's submission, proof, citation, or experiment gate.

## Existing installations

Use the full `skills/skills-codex/` pack with this selection mechanism. The two
old partial reviewer overlays remain available for existing links, but receive
no new workflow features. Do not delete their directories or overwrite customized
installed skills during migration. See the Codex README for project-link and
global-copy migration procedures.

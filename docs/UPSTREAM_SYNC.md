# Maintained upstream integration

Source baseline: upstream `3c2cf025398bf4370ecad0f0ade11c5e1a62de36` (2026-11-30).
The custom branch imports the selected changes below rather than merging every
upstream commit. Commit ancestry alone therefore does not describe feature parity.

## Included

- Queued-call cancellation for Codex, Grok and Antigravity bridges (#510).
- Research Wiki exact arXiv identity and page-frontmatter deduplication (#509, #512).
- Complete arXiv ID verification (#502).
- SSH source/config synchronization and reuse of validated environments (#497).
- Bounded watchdog checks and exact tmux/screen matching (#501, #513).
- Exact, unique experiment-queue screen cleanup; ambiguous sessions are preserved (#514).
- Read-timeout/disconnection retries in Keenable and Semantic Scholar (#511).
- Task-grounded analysis, material limitations, derivations and presentation output (#504).
- Optional Model Worker authoring service and independent writer selection (#486).
- HERO Session Handoff integration documentation (#490), maintained externally in
  https://github.com/wanshuiyin/HERO-Anti-OverDefense/tree/main/skills/session-handoff .
- Gemini review API default/model-request update (#508).
- Research Refine stops on resolved substantive issues. Numeric thresholds apply
  only when explicitly requested; an unmet requested threshold blocks planning handoff (#504).

The Model Worker is unrelated to Modal cloud compute. It gives a configured
writer file tools and a persistent reply session; it does not replace a reviewer.
The executor still establishes facts, checks claims/citations and runs builds.
Without an explicitly selected and available writer, the executor writes directly.
Provider authentication and paid-use authorization remain separate prerequisites;
no model or paid backend is enabled merely by importing the service.

### 2026-12-08 follow-up (upstream through `ae2e4ae`)

- MCP jobId containment in codex-image2 and claude-review (#521).
- OpenAlex API key kept out of error messages (#520).
- Model Worker: cancelled queued calls never start; incoming request IDs validated (#516).
- experiment-queue manifest keeps `conda_hook` and the GPU threshold (#515).
- Gemini literature discovery through the Antigravity CLI (#518), integrated under the
  project switch: `.aris/gemini-search.json` still resolves the model (default `off`),
  AGY is called with that model explicitly (`agy --sandbox --model ...`), and Gemini CLI
  `-m` remains the fallback. Not taken: AGY calls without `--model`, and the
  `gemini-mcp-tool` MCP fallback (it can ignore the selected model).
- Refreshed community QR image (#519).
- Optional Cursor CLI bridge `mcp-servers/cursor-exec` (#507). Opt-in only: no installer
  registration, reviewer route default, or account setup is added.
- HERO Goal Pulse documentation for Codex and Claude Code (#488, #489, #491), rewritten as
  **opt-in**: it is enabled only after an explicit project or user opt-in; starting a Goal,
  installing ARIS, or ordinary chat never enables it. The Codex managed `AGENTS.md` block
  carries the opt-in wording.

## Custom behavior preserved

Project-local Gemini literature/Idea Creator switches, explicit reviewer profiles,
Claude reviewer routing and the expanded target-scale pilot limits remain in force.
Existing project installations stay pinned to their own commits. Updating this
branch does not authorize relinking existing projects or changing active jobs.

## Deferred integrations

None of the items deferred on 2026-11-30 remain deferred; see the follow-up above.

Windows installation changes, community images, promotional news and the optional
outbound-publication review example are outside this selective update.

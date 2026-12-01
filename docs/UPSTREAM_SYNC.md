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

## Custom behavior preserved

Project-local Gemini literature/Idea Creator switches, explicit reviewer profiles,
Claude reviewer routing and the expanded target-scale pilot limits remain in force.
Existing project installations stay pinned to their own commits. Updating this
branch does not authorize relinking existing projects or changing active jobs.

## Deferred integrations

- HERO Goal Pulse: recorded for a future explicit Codex-executor trial. No timer,
  lifecycle instruction, external skill installation or automatic activation is
  introduced by this integration. Claude-specific reminder behavior is also deferred.
- Cursor CLI bridge: recorded only. No bridge source, registration, reviewer route
  or account setup is included in this integration.

Windows installation changes, community images, promotional news and the optional
outbound-publication review example are outside this selective update.

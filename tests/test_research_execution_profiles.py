"""Keep both executable skill packs aligned when importing upstream workflows."""

from pathlib import Path

import pytest


@pytest.fixture(params=["skills", "skills/skills-codex"], ids=["claude", "codex"])
def pack(request):
    return Path(__file__).resolve().parents[1] / request.param


def skill(pack, name):
    return (pack / name / "SKILL.md").read_text(encoding="utf-8")


def test_effort_controls_pilot_breadth_and_preserves_one_paired_seed(pack):
    contract = (pack / "shared-references/effort-contract.md").read_text(encoding="utf-8")
    assert "| idea-creator | pilots | 2-4 | 3-5 | 5-6 | 8-10 |" in contract
    assert "| experiment-plan | seeds | 1 | 1 | 1 | 1 |" in contract
    assert "smoke + multi-seed" not in contract
    for name in ("idea-discovery", "idea-creator"):
        text = skill(pack, name)
        for key, value in {
            "PILOT_MAX_HOURS": 24, "PILOT_TIMEOUT_HOURS": 32, "MAX_GPUS_PER_PILOT": 2,
            "MAX_PILOT_IDEAS": 10, "MAX_TOTAL_GPU_HOURS": 480,
        }.items():
            assert f"**{key} = {value}**" in text
    plan = skill(pack, "experiment-plan")
    assert "DEFAULT_SEEDS = 1" in plan and "one paired seed" in plan
    assert "M1 Directional Smoke" in plan and "UNCERTAIN" in plan


def test_independent_ideation_then_ranking_then_novelty(pack):
    creator = skill(pack, "idea-creator")
    generation = creator.split("### Phase 2:", 1)[1].split("### Phase 3:", 1)[0]
    assert "Verified baseline codebase chain" in generation
    assert "effort-selected number of concrete ideas" in generation
    assert "brainstorm_primary" in generation and "brainstorm_secondary" in generation
    assert "`gpt-6-sol` with `xhigh`" in generation
    assert "`gpt-6.3-astra` with `high`" in generation
    ranking = creator.split("### Phase 4:", 1)[1].split("### Phase 5:", 1)[0]
    assert "fresh blind ranking" in ranking
    assert "PILOT-POLICY.md" in ranking
    assert ranking.index("ranks ALL candidates first") < ranking.index("2. **Novelty check")
    assert "top 2-3" not in ranking and "mcp__codex__" not in creator
    discovery = skill(pack, "idea-discovery")
    assert "-w1" in discovery and "frozen project discovery RUN" in discovery
    assert "Reuse a valid pre-pilot novelty receipt" in discovery


def test_deployment_consent_reaches_pilots_and_bridge(pack):
    pipeline = skill(pack, "research-pipeline")
    for caller, child in (
        (pipeline, "idea-discovery"), (pipeline, "experiment-bridge"),
        (skill(pack, "idea-discovery"), "idea-creator"),
    ):
        command = next(line for line in caller.splitlines() if line.startswith(f'/{child} "$'))
        assert "auto deploy: $AUTO_DEPLOY" in command
        assert "base repo: $BASE_REPO" in command
    bridge = skill(pack, "experiment-bridge")
    assert bridge.index("Pre-deployment gate") < bridge.index("/run-experiment [sanity")
    assert "stop autonomous deployment" in bridge and "[local-only]" in bridge
    assert "M1 Directional Smoke" in bridge and "explicit `GO`" in bridge
    assert "UNCERTAIN" in bridge and "plan-only" in bridge
    assert "codex-reply" not in (pack / "shared-references/external-cadence.md").read_text(encoding="utf-8")


def test_paper_diagrams_honor_project_defaults_and_keep_real_evidence(pack):
    writer = skill(pack, "paper-writing")
    figures = skill(pack, "paper-figure")
    for text in (writer, figures):
        assert text.index("--illustration <mode>") < text.index(".aris/paper-illustration.json")
        assert "native FigureSpec default" in text
        assert "3D-EXPERIMENT-FIGURES.md" in text
        assert "Type 3" in text and "pdffonts" in text
    assert "--illustration <resolved-mode>" in writer
    assert "never use generated pixels as experimental result grids" in writer
    plan = skill(pack, "paper-plan")
    assert "separate main-text limit is at least 7 pages" in plan
    assert "Exclude flowcharts" in plan
    assert "total-only limit" in plan

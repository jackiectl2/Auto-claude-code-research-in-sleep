"""Behavioral tests for deterministic reviewer selection; no models are invoked."""

import json
from pathlib import Path
import subprocess
import sys

import pytest

from tools.reviewer_route import resolve_route


def configure(project, **config):
    directory = project / ".aris"
    directory.mkdir(exist_ok=True)
    (directory / "reviewer.json").write_text(json.dumps(config))


@pytest.mark.parametrize("tree", ["skills", "skills/skills-codex"])
def test_project_review_instructions_delegate_to_project_launcher(tree):
    guide = Path(__file__).resolve().parents[1] / tree / "shared-references/reviewer-backends.md"
    direct = guide.read_text().split("### Direct Codex CLI", 1)[1].split("If the project has no wrapper", 1)[0]
    assert "CODEX-PARALLEL-REVIEW.md" in direct
    assert "python3 tools/codex_parallel_review.py" not in direct
    assert "--profile discovery" in direct


@pytest.mark.parametrize("tree", ["skills", "skills/skills-codex"])
def test_idea_discovery_delegates_codex_phase_profiles(tree):
    skills = Path(__file__).resolve().parents[1] / tree
    discovery = (skills / "idea-discovery/SKILL.md").read_text()
    creator = (skills / "idea-creator/SKILL.md").read_text()
    generation = discovery.split("### Phase 2:", 1)[1].split("### Phase 3:", 1)[0]
    for profile in ("brainstorm_primary", "brainstorm_secondary", "triage"):
        for instructions in (generation, creator):
            assert f"--profile {profile}`" in instructions
    assert "--profile idea_creator" not in creator
    # Parent summaries must not turn a standalone default into an explicit override.
    for phase in ("2", "3", "4", "4.5"):
        body = discovery.split(f"### Phase {phase}:", 1)[1].split("### Phase ", 1)[0]
        if phase != "2":
            assert "--profile discovery" in body
        assert "gpt-" not in body.split("**What this does:**", 1)[1].split("\n\n", 1)[0].lower()


@pytest.mark.parametrize("tree", ["skills", "skills/skills-codex"])
def test_project_review_examples_match_both_hosts(tree):
    pack = Path(__file__).resolve().parents[1] / tree
    for skill in ("research-pipeline", "experiment-bridge", "auto-review-loop", "paper-writing",
                  "rebuttal", "resubmit-pipeline", "integrity-forensics"):
        text = (pack / skill / "SKILL.md").read_text().lower()
        assert "gpt-6-sol" in text and "xhigh" in text, skill
        if skill == "integrity-forensics":
            assert "integrity-forensics.md" in text and "`forensics` profile" in text
        else:
            assert "gpt-6-astra" not in text, skill
        if skill in ("paper-writing", "rebuttal", "resubmit-pipeline"):
            assert "--profile paper" in text


@pytest.mark.parametrize("host", ["codex", "claude-code", "copilot"])
@pytest.mark.parametrize("tier,effort", [("deep", "ultra"), ("regular", "xhigh")])
def test_host_defaults(tmp_path, host, tier, effort):
    route = resolve_route(tmp_path, host, tier)
    assert route["backend"] == "codex"
    assert route["transport"] == "exec"
    assert route["source"] == "host-default"
    assert route["model"] == "gpt-6-astra"
    assert route["effort"] == effort
    assert route["fresh_tool"] == "codex exec"
    assert route["continuation_tool"] == "codex exec resume"


@pytest.mark.parametrize("profile", [
    "literature", "brainstorm_primary", "brainstorm_secondary", "triage", "discovery", "forensics", "final",
])
def test_codex_cli_phase_profiles(tmp_path, profile):
    configure(tmp_path, backend="codex", model="custom-main", effort="high",
              profiles={"paper": {"model": "custom-paper", "effort": "max"}})
    path = tmp_path / ".aris/codex-cli-review.json"
    path.write_text(json.dumps({"transport": "exec", "max_parallel": 4, "profiles": {
        profile: {"model": "custom-" + profile, "effort": "xhigh"}
    }}))
    route = resolve_route(tmp_path, "claude-code", profile=profile)
    assert (route["model"], route["effort"], route["transport"]) == ("custom-" + profile, "xhigh", "exec")
    assert resolve_route(tmp_path, "codex", profile="research")["model"] == "custom-main"
    assert resolve_route(tmp_path, "codex", profile="paper")["model"] == "custom-paper"
    assert resolve_route(tmp_path, "codex", profile=profile, model="explicit")["model"] == "explicit"
    assert resolve_route(tmp_path, "codex", profile=profile, reviewer="grok")["model"] == "grok-4.7"


def test_old_codex_cli_config_and_aris_defaults(tmp_path):
    configure(tmp_path, backend="codex", model="aris-default", effort="aris-default")
    (tmp_path / ".aris/codex-cli-review.json").write_text('{"max_parallel": 2, "scope": "one-shot"}')
    route = resolve_route(tmp_path, "claude-code", tier="regular")
    assert (route["transport"], route["model"], route["effort"]) == ("exec", "gpt-6-astra", "xhigh")
    with pytest.raises(ValueError, match="missing model/effort"):
        resolve_route(tmp_path, "claude-code", profile="triage")


@pytest.mark.parametrize("value", ['{', '[]', '{"transport": "mcp"}', '{"max_parallel": 0}', '{"profiles": 3}'])
def test_codex_cli_config_invalid_only_for_codex(tmp_path, value):
    configure(tmp_path, backend="codex")
    (tmp_path / ".aris/codex-cli-review.json").write_text(value)
    with pytest.raises(ValueError):
        resolve_route(tmp_path, "claude-code")
    assert resolve_route(tmp_path, "claude-code", reviewer="claude-code")["transport"] == "mcp"


def test_priority_and_same_provider_options(tmp_path):
    configure(tmp_path, backend="gemini", model="gemini-custom", effort="max")
    route = resolve_route(tmp_path, "codex", default_reviewer="grok")
    assert (route["backend"], route["model"], route["effort"], route["source"]) == ("antigravity", "gemini-custom", "max", "project")
    route = resolve_route(tmp_path, "codex", reviewer="antigravity", model="gemini-override")
    assert (route["model"], route["effort"], route["source"]) == ("gemini-override", "max", "inline")
    route = resolve_route(tmp_path, "codex", reviewer="gemini", effort="high")
    assert (route["model"], route["effort"]) == ("gemini-custom", "high")


def test_switching_provider_does_not_inherit_project_options(tmp_path):
    configure(tmp_path, backend="antigravity", model="gemini-custom", effort="max")
    route = resolve_route(tmp_path, "codex", reviewer="grok")
    assert (route["model"], route["effort"]) == ("grok-4.7", "xhigh")
    route = resolve_route(tmp_path, "codex", reviewer="claude-code")
    assert (route["model"], route["effort"]) == (None, None)
    route = resolve_route(tmp_path, "codex", reviewer="grok", model="grok-custom", effort="high")
    assert (route["model"], route["effort"]) == ("grok-custom", "high")


def test_partial_project_config_uses_host_default(tmp_path):
    configure(tmp_path, effort="high")
    route = resolve_route(tmp_path, "copilot", default_reviewer="grok")
    assert (route["backend"], route["effort"], route["source"]) == ("grok", "high", "project")


@pytest.mark.parametrize("alias,backend,tool", [("gemini", "antigravity", "mcp__antigravity__antigravity"), ("claude", "claude-code", "mcp__claude-review__review"), ("claude-review", "claude-code", "mcp__claude-review__review")])
def test_aliases(tmp_path, alias, backend, tool):
    route = resolve_route(tmp_path, "codex", reviewer=alias)
    assert route["backend"] == backend
    assert route["fresh_tool"] == tool


@pytest.mark.parametrize("backend", ["oracle-pro", "agy", "manual", "copilot", "copilot-native"])
def test_legacy_routes_retain_identity_and_options(tmp_path, backend):
    route = resolve_route(tmp_path, "copilot", reviewer=backend, model="legacy-model", effort="low")
    assert route["backend"] == backend
    assert route["transport"] == "legacy"
    assert route["model"] == "legacy-model"
    assert route["effort"] == "low"
    assert route["fresh_tool"] is None
    assert route["continuation_tool"] is None


@pytest.mark.parametrize("effort", ["low", "medium", "unknown"])
def test_codex_rejects_lower_or_unknown_effort(tmp_path, effort):
    with pytest.raises(ValueError, match="Codex reviewer effort"):
        resolve_route(tmp_path, "codex", effort=effort)


@pytest.mark.parametrize("backend,effort", [("codex", "high"), ("codex", "xhigh"), ("codex", "max"), ("codex", "ultra"), ("antigravity", "max"), ("grok", "xhigh")])
def test_supported_efforts(tmp_path, backend, effort):
    assert resolve_route(tmp_path, "codex", reviewer=backend, effort=effort)["effort"] == effort


def test_project_phase_profiles_do_not_change_other_providers(tmp_path):
    configure(
        tmp_path,
        backend="codex", model="gpt-6.1-sol", effort="max",
        profiles={
            "idea_creator": {"model": "gpt-6-sol", "effort": "xhigh"},
            "paper": {"model": "gpt-6-sol", "effort": "xhigh"},
        },
    )
    assert (resolve_route(tmp_path, "claude-code", "deep")["model"],
            resolve_route(tmp_path, "claude-code", "deep")["effort"]) == ("gpt-6.1-sol", "max")
    for profile in ("idea_creator", "paper"):
        route = resolve_route(tmp_path, "claude-code", "deep", profile=profile)
        assert (route["model"], route["effort"]) == ("gpt-6-sol", "xhigh")
    override = resolve_route(tmp_path, "claude-code", "deep", profile="paper", model="gpt-6-astra", effort="xhigh")
    assert (override["model"], override["effort"]) == ("gpt-6-astra", "xhigh")
    other = resolve_route(tmp_path, "claude-code", "deep", profile="paper", reviewer="grok")
    assert (other["model"], other["effort"]) == ("grok-4.7", "xhigh")


def test_claude_model_and_effort_use_config_without_fabricated_evidence(tmp_path):
    route = resolve_route(
        tmp_path,
        "claude-code",
        reviewer="claude-code",
        model="configured-model",
        effort="high",
    )
    assert route["model"] == "configured-model"
    assert route["effort"] == "high"
    with pytest.raises(ValueError, match="Claude reviewer effort"):
        resolve_route(tmp_path, "codex", reviewer="claude-code", effort="ultra")


@pytest.mark.parametrize("text", ['{', '[]', '{"backend": "missing"}', '{"backend": null}', '{"model": 4}', '{"effort": ""}', '{"profiles": {}}'])
def test_invalid_config_is_not_silently_ignored(tmp_path, text):
    directory = tmp_path / ".aris"
    directory.mkdir()
    (directory / "reviewer.json").write_text(text)
    with pytest.raises(ValueError):
        resolve_route(tmp_path, "codex", reviewer="grok")


def test_cli_json_and_clear_config_error(tmp_path):
    command = [sys.executable, str(Path(__file__).resolve().parents[1] / "tools/reviewer_route.py"), "--project", str(tmp_path), "--host", "codex", "--reviewer", "grok"]
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 0
    assert json.loads(result.stdout)["backend"] == "grok"
    configure(tmp_path, backend="unknown")
    result = subprocess.run(command, capture_output=True, text=True)
    assert result.returncode == 2
    assert result.stdout == ""
    assert "reviewer route error:" in result.stderr
    assert "Traceback" not in result.stderr


@pytest.mark.parametrize("backend,model,effort", [("antigravity", "gemini-4-neon-high", "high"), ("grok", "grok-4.7", "xhigh"), ("claude-code", None, None)])
def test_bridge_defaults(tmp_path, backend, model, effort):
    route = resolve_route(tmp_path, "codex", reviewer=backend)
    assert (route["model"], route["effort"], route["transport"]) == (model, effort, "mcp")
    assert route["continuation_tool"] is not None


@pytest.mark.parametrize("backend,effort", [("antigravity", "ultra"), ("grok", "max")])
def test_bridge_rejects_unsupported_effort(tmp_path, backend, effort):
    with pytest.raises(ValueError, match="reviewer effort must"):
        resolve_route(tmp_path, "codex", reviewer=backend, effort=effort)


@pytest.mark.parametrize("host", ["claude-code", "codex"])
def test_only_explicit_journal_reviewer_gets_neon_xhigh(tmp_path, host):
    configure(tmp_path, backend="antigravity")
    for profile in (None, "research", "idea_creator", "paper", "discovery", "final"):
        route = resolve_route(tmp_path, host, profile=profile)
        assert (route["model"], route["effort"]) == ("gemini-4-neon-high", "high")
    route = resolve_route(tmp_path, host, reviewer="gemini", profile="journal")
    assert (route["model"], route["effort"]) == ("gemini-4-neon-xhigh", "xhigh")
    other = resolve_route(tmp_path, host, reviewer="grok", profile="journal")
    assert (other["model"], other["effort"]) == ("grok-4.7", "xhigh")


def test_journal_profile_preserves_user_overrides(tmp_path):
    configure(tmp_path, backend="gemini", profiles={"journal": {"model": "gemini-other", "effort": "medium"}})
    route = resolve_route(tmp_path, "codex", profile="journal")
    assert (route["model"], route["effort"]) == ("gemini-other", "medium")
    route = resolve_route(tmp_path, "codex", profile="journal", model="gemini-explicit", effort="high")
    assert (route["model"], route["effort"]) == ("gemini-explicit", "high")

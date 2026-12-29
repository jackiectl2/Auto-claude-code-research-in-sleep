"""Isolation across project pins, standalone installs and copied updates."""
import os
import subprocess
from pathlib import Path

import pytest


TOOLS = Path(__file__).resolve().parents[1] / "tools"
PREVIEW = 'python3 ../new-project-jc-aris/scripts/switch_aris_version.py --project "$PWD"'
pytestmark = pytest.mark.skipif(os.name == "nt", reason="POSIX Bash installers")


@pytest.fixture(params=["claude", "codex"])
def project(request, tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.setenv("TMPDIR", str(tmp_path))
    project = tmp_path / "project with spaces"
    project.mkdir()
    if request.param == "codex":
        (project / ".agents").mkdir()  # trigger auto-delegation to the Codex installer
    doc = project / ("CLAUDE.md" if request.param == "claude" else "AGENTS.md")
    doc.write_text("# Local notes\n")
    pointer = Path.home() / ".aris/repo"
    pointer.parent.mkdir(parents=True)
    pointer.write_text("keep me\n")
    return project, doc, pointer


def make_repo(repo):
    (repo / "tools").mkdir(parents=True)
    for prefix in ["skills", "skills/skills-codex"]:
        skill = repo / prefix / "alpha"
        skill.mkdir(parents=True)
        (skill / "SKILL.md").write_text("# alpha\n")
    return repo


def run(script, *args, cwd=None, check=True):
    return subprocess.run(
        ["bash", TOOLS / script, *args], cwd=cwd, text=True, capture_output=True,
        stdin=subprocess.DEVNULL, check=check,
    )


def test_quiet_preview_and_pointer_opt_out(project, tmp_path):
    root, doc, pointer = project
    repo = make_repo(tmp_path / "repo")
    before = set(root.rglob("*"))
    cmd = ["install_aris.sh", root, "--aris-repo", repo, "--quiet", "--no-global-pointer"]
    preview = run(*cmd, "--dry-run")
    assert "Plan summary:" in preview.stdout and "CREATE:" in preview.stdout
    assert "Global pointer unchanged" in preview.stdout
    assert set(root.rglob("*")) == before
    run(*cmd)
    assert "--no-global-pointer" in doc.read_text()
    assert pointer.read_text() == "keep me\n"
    run(*cmd, "--reconcile")
    assert pointer.read_text() == "keep me\n"
    run(*cmd, "--uninstall")
    assert pointer.read_text() == "keep me\n"


def test_pin_is_automatic_and_reconcile_cannot_move_it(project, tmp_path):
    root, doc, pointer = project
    repo = make_repo(tmp_path / "old")
    other = make_repo(tmp_path / "new")
    (root / ".aris").mkdir()
    (root / ".aris/aris-source.json").write_text("{}")
    cmd = ["install_aris.sh", root, "--quiet", "--aris-repo"]
    run(*cmd, repo)
    run(*cmd, repo, "--reconcile")
    original = doc.read_text()
    assert PREVIEW in original
    assert "tools/install_aris" not in original and "tools/smart_update" not in original
    assert original.startswith("# Local notes")
    for extra in ([], ["--reconcile"]):
        conflict = run(*cmd, other, *extra, check=False)
        assert conflict.returncode != 0 and PREVIEW in conflict.stderr
    assert doc.read_text() == original
    assert pointer.read_text() == "keep me\n"
    (link,) = root.glob(".*/skills/alpha")
    assert link.resolve().is_relative_to(repo.resolve())
    link.unlink()
    link.symlink_to(other / "skills/alpha")
    for extra in (["--dry-run"], []):
        conflict = run(*cmd, repo, "--reconcile", *extra, check=False)
        assert conflict.returncode != 0
        assert link.resolve() == (other / "skills/alpha").resolve()


def test_copied_update_respects_pointer_and_pin(project, tmp_path):
    root, doc, pointer = project
    codex = doc.name == "AGENTS.md"
    script = "smart_update_codex.sh" if codex else "smart_update.sh"
    local = root / (".agents/skills" if codex else ".claude/skills")
    local.mkdir(parents=True)
    source = make_repo(tmp_path / "repo") / "skills"
    cmd = [script, "--local", local, "--upstream", source, "--apply", "--add-new"]
    run(*cmd, "--no-global-pointer")
    assert (local / "alpha/SKILL.md").is_file()
    assert pointer.read_text() == "keep me\n"
    run(*cmd)
    assert Path(pointer.read_text().strip()).resolve() == TOOLS.parent
    pointer.write_text("keep me\n")
    (root / ".aris").mkdir()
    (root / ".aris/aris-source.json").write_text("{}")
    for args in (["--project", root, "--apply"], ["--apply"], cmd[1:]):
        refused = run(script, *args, cwd=root, check=False)
        assert refused.returncode != 0 and PREVIEW in refused.stderr
    assert pointer.read_text() == "keep me\n"

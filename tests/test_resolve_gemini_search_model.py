from __future__ import annotations

from datetime import date
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pytest

from tools.resolve_gemini_search_model import ARGON_MODEL, OFF_MODEL, UPSTREAM_MODEL, resolve_model


@patch("tools.resolve_gemini_search_model.date", wraps=date)
def test_new_project_literature_choices_and_free_tier_gate(clock) -> None:
    clock.today.return_value = date(2026, 11, 30)
    with TemporaryDirectory() as temp:
        project = Path(temp)
        config_dir = project / ".aris"
        config_dir.mkdir()
        config = config_dir / "gemini-search.json"
        config.write_text(json.dumps({"model": "off", "paid_authorized": False, "free_tier_verified": False}))
        assert resolve_model(project) == OFF_MODEL
        for model in ("gemini-2.5-flash", "gemini-2.5-pro"):
            config.write_text(json.dumps({"model": model, "paid_authorized": False, "free_tier_verified": False}))
            try:
                resolve_model(project)
            except ValueError as exc:
                assert "Verify free tier" in str(exc)
            else:
                raise AssertionError("2.5 must not run without verified free tier or paid authorization")
            config.write_text(json.dumps({"model": model, "paid_authorized": False, "free_tier_verified": True}))
            assert resolve_model(project) == model
        for model in (UPSTREAM_MODEL, ARGON_MODEL):
            config.write_text(json.dumps({"model": model, "paid_authorized": True, "free_tier_verified": False}))
            assert resolve_model(project) == model


@pytest.mark.parametrize("model", ["gemini-2.5-flash", "gemini-2.5-pro"])
def test_retired_literature_models_stop_even_if_authorized(tmp_path, model) -> None:
    config = tmp_path / ".aris" / "gemini-search.json"
    config.parent.mkdir()
    config.write_text(json.dumps({"model": model, "paid_authorized": True, "free_tier_verified": True}))
    with patch("tools.resolve_gemini_search_model.date", wraps=date) as clock:
        clock.today.return_value = date(2026, 12, 1)
        with pytest.raises(ValueError, match="may now redirect"):
            resolve_model(tmp_path)


def test_project_switch_resolves_from_nested_working_directory() -> None:
    with TemporaryDirectory() as temp:
        project = Path(temp)
        (project / ".aris").mkdir()
        nested = project / "experiments" / "pilot"
        nested.mkdir(parents=True)
        config = project / ".aris" / "gemini-search.json"
        config.write_text(json.dumps({"argon_enabled": False, "argon_paid_authorized": False}))
        assert resolve_model(nested) == UPSTREAM_MODEL
        config.write_text(json.dumps({"argon_enabled": True, "argon_paid_authorized": True}))
        assert resolve_model(nested) == ARGON_MODEL


def test_argon_requires_project_authorization() -> None:
    with TemporaryDirectory() as temp:
        project = Path(temp)
        (project / ".aris").mkdir()
        (project / ".aris" / "gemini-search.json").write_text(
            json.dumps({"argon_enabled": True, "argon_paid_authorized": False})
        )
        try:
            resolve_model(project)
        except ValueError:
            pass
        else:
            raise AssertionError("Argon literature search must require authorization")


def test_legacy_project_preserves_argon_default() -> None:
    with TemporaryDirectory() as temp:
        project = Path(temp)
        (project / ".aris").mkdir()
        (project / ".aris" / "installed-skills.txt").write_text("repo_root\t/example\n")
        assert resolve_model(project) == ARGON_MODEL


def test_unrelated_directory_cannot_silently_select_paid_argon() -> None:
    with TemporaryDirectory() as temp:
        try:
            resolve_model(Path(temp))
        except ValueError as exc:
            assert "No ARIS project found" in str(exc)
        else:
            raise AssertionError("An unrelated working directory must fail closed")


def test_explicit_project_root_resolves_switch_from_temporary_working_directory() -> None:
    with TemporaryDirectory() as temp:
        root = Path(temp)
        project = root / "project"
        scratch = root / "scratch"
        (project / ".aris").mkdir(parents=True)
        scratch.mkdir()
        (project / ".aris" / "gemini-search.json").write_text(
            json.dumps({"argon_enabled": False, "argon_paid_authorized": False})
        )
        resolver = Path(__file__).resolve().parents[1] / "tools" / "resolve_gemini_search_model.py"
        result = subprocess.run(
            [sys.executable, str(resolver), "--project-root", str(project)],
            cwd=scratch, capture_output=True, text=True, check=False,
        )
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == UPSTREAM_MODEL

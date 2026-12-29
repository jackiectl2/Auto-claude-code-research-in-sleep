"""Offline coverage of the billing option sent to each Antigravity CLI."""
import json
import runpy
from pathlib import Path

import pytest

SERVERS = Path(__file__).resolve().parents[1] / "mcp-servers"
FLAG = "ARIS_AGY_USE_G1_CREDITS"


def check_settings(args, enabled):
    assert args.count("--settings") == 1
    payload = json.loads(args[args.index("--settings") + 1])
    assert payload["useG1Credits"] is enabled
    assert set(payload) == {"useG1Credits"}


@pytest.mark.parametrize("setting", [None, "false", "true", "typo"])
def test_credits_for_writer_and_reviewers(monkeypatch, tmp_path, setting):
    if setting is None:
        monkeypatch.delenv(FLAG, raising=False)
    else:
        monkeypatch.setenv(FLAG, setting)
    enabled = setting == "true"
    worker = runpy.run_path(str(SERVERS / "model-worker/server.py"))
    reviewer = runpy.run_path(str(SERVERS / "antigravity-exec/server.py"))
    opts = dict(backend="antigravity", model="gemini-4-neon-xhigh", effort="xhigh",
                timeout_sec=90, cwd=str(tmp_path))
    log = tmp_path / "test.log"
    for thread in (None, "existing-thread"):
        check_settings(worker["build_argv"](opts, tmp_path / "prompt", log, thread), enabled)
        check_settings(reviewer["build_argv"](opts, str(log), thread), enabled)
    for backend in ("claude-code", "grok"):
        other = dict(opts, backend=backend, effort="high")
        assert "--settings" not in worker["build_argv"](other, log, log, None)

    # Exercise the older gemini-review bridge only on its agy path.
    monkeypatch.setenv("GEMINI_REVIEW_STATE_DIR", str(tmp_path / "state"))
    bridge = runpy.run_path(str(SERVERS / "gemini-review/server.py"))
    run = bridge["run_agy_cli_review"]
    seen = []

    def capture(argv, **kwargs):
        seen.append(argv)
        return None, "offline test", 0

    monkeypatch.setitem(run.__globals__, "find_agy_bin", lambda: "fake-agy")
    monkeypatch.setitem(run.__globals__, "run_process_tree", capture)
    run("Review", history=[], model=None, system="", image_paths=[])
    assert len(seen) == 1
    check_settings(seen[0], enabled)

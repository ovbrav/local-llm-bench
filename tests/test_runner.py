import json

from llmbench import report, runner
from llmbench.cli import _demo_answer, main
from llmbench.client import Reply, ScriptedClient


def test_run_resumes_and_reports(tmp_path):
    client = ScriptedClient(_demo_answer)
    path = runner.run_model(client, "m", tmp_path / "runs", limit=2)
    assert len(path.read_text().splitlines()) == 6
    runner.run_model(client, "m", tmp_path / "runs", limit=3)  # only the 3 new items run
    assert len(client.calls) == 9
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    assert len({r["id"] for r in rows}) == 9
    summaries = report.write_report(tmp_path / "runs", tmp_path)
    assert summaries["m"]["code"]["n"] == 3
    assert (tmp_path / "chart.png").stat().st_size > 1000
    assert "| m |" in (tmp_path / "SUMMARY.md").read_text()


def test_server_errors_score_zero(tmp_path):
    class Down:
        def chat(self, *a, **k):
            return Reply(text="", error="URLError: refused")

    path = runner.run_model(Down(), "x", tmp_path, limit=1)
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    assert all(r["score"] == 0 and r["error"] for r in rows)


def test_reply_speed_math():
    r = Reply(text="x", completion_tokens=101, ttft_s=1.0, total_s=3.0, finish_reason="length")
    assert r.tokens_per_s == 50 and r.truncated


def test_wilson_interval():
    lo, hi = report.wilson(15, 30)
    assert 0.33 < lo < 0.34 and 0.66 < hi < 0.67


def test_cli_demo_runs(capsys):
    assert main(["demo", "--limit", "1"]) == 0
    assert "demo-model" in capsys.readouterr().out

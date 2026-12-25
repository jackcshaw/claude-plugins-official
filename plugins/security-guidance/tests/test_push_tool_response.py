# SPDX-License-Identifier: Apache-2.0

"""Push output can arrive as a Bash result, plain text, or text blocks."""
import pytest

from conftest import bash_payload, make_repo, metrics_of, run_hook


HEADER = "To example"
RANGE = "   abc1234..def5678  main -> main"
OUTPUT = f"{HEADER}\n{RANGE}\n"


@pytest.mark.parametrize("response", [
    OUTPUT,
    [{"type": "text", "text": HEADER}, {"type": "text", "text": RANGE}],
    [HEADER, RANGE],
    {"stdout": "", "stderr": OUTPUT, "interrupted": False},
], ids=["text", "text-blocks", "lines", "bash"])
def test_push_reads_range_from_tool_response(tmp_path, hook_env, response):
    repo = make_repo(tmp_path / "repo")
    payload = bash_payload(repo, "git push origin main")
    payload["tool_response"] = response
    code, stdout, stderr = run_hook(payload, hook_env)
    assert code == 0, stderr
    # A different tip from HEAD means the hook saw the range, not empty output.
    assert metrics_of(stdout)["skip_reason"] == 44


def test_interrupted_push_still_skips_before_range_check(tmp_path, hook_env):
    payload = bash_payload(tmp_path, "git push origin main", stderr=OUTPUT)
    payload["tool_response"]["interrupted"] = True
    code, stdout, stderr = run_hook(payload, hook_env)
    assert code == 0, stderr
    assert metrics_of(stdout)["skip_reason"] == 21

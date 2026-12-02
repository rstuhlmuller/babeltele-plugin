"""Exercise the encoder, configured hooks, and Codex stdin handoff."""

import json
import os
import re
from pathlib import Path
import subprocess
import tempfile

plugin = Path(__file__).resolve().parents[1] / "plugins" / "babeltele"
script = plugin / "babeltele-codex"
hooks = json.loads((plugin / "hooks" / "hooks.json").read_text())["hooks"]
prompt = "The configuration that you changed, which broke the application, must be restored.\n"

with tempfile.TemporaryDirectory(prefix="babeltele smoke ") as temp:
    env = {
        **os.environ,
        "XDG_CONFIG_HOME": temp,
        "XDG_STATE_HOME": temp,
        "PLUGIN_ROOT": str(plugin),
    }
    state = Path(temp) / "babeltele-codex"
    state.mkdir()
    mode_file = state / "mode"

    def run(*args, data=prompt, check=True):
        return subprocess.run(
            args, input=data, env=env, text=True, capture_output=True, check=check
        )

    report = plugin / "savings.py"
    assert "No BabelTele token counts" in run("python3", report).stdout

    for mode, level, optimize in [
        (None, "2", "tokens"),
        ("1", "1", "tokens"),
        ("2", "2", "tokens"),
        ("3", "3", "tokens"),
        ("3 chars", "3", "chars"),
    ]:
        if mode is not None:
            mode_file.write_text(f"{mode}\n")
        expected = run("babeltele", "--level", level, "--optimize", optimize).stdout
        assert run(script, "encode").stdout == expected

        literals = ['"cost"', "'application'", '`--level 2`', r'"a\"b"', '“configuration”']
        mixed_prompt = f"The configuration must contain {', '.join(literals)}.\n"
        mixed_output = run(script, "encode", data=mixed_prompt).stdout
        assert all(literal in mixed_output for literal in literals)
        assert "ZXQBT" not in mixed_output

        for event in ("SessionStart", "SubagentStart"):
            envelope = json.dumps({"hook_event_name": event, "cwd": temp})
            command = hooks[event][0]["hooks"][0]["command"]
            guidance = run("/bin/sh", "-c", command, data=envelope).stdout
            assert f"`babeltele --level {level} --optimize {optimize}`" in guidance
            assert f"pipe the text to the `encode` subcommand of `{script}`" in guidance
            if event == "SessionStart":
                assert guidance.startswith("Reason in BabelTele from the start.")
                assert "Write routine activity narration directly in BabelTele." in guidance
                assert "your first commentary message and pre-tool announcements" in guidance
                assert "Check config → verify defaults." in guidance
                assert "Keep meaningful status updates, blockers, requests for user action, final answers, and deliverables in plain English." in guidance
            else:
                assert guidance.startswith("As a subagent, use BabelTele exclusively")
                assert "final reply to your parent" in guidance
                assert "The parent writes any user-facing English updates and final answers." in guidance

    fake_codex = Path(temp) / "codex"
    fake_codex.write_text('#!/bin/sh\n[ "$#" -eq 2 ] && [ "$1" = exec ] && [ "$2" = - ] || exit 1\ncat\n')
    fake_codex.chmod(0o700)
    env["PATH"] = f"{temp}:{env['PATH']}"

    submitted = run(script, "exec").stdout
    assert submitted.startswith("Reason in BabelTele from the start.")
    assert "Write routine activity narration directly in BabelTele." in submitted
    assert "your first commentary message and pre-tool announcements" in submitted
    assert "Check config → verify defaults." in submitted
    assert "Keep meaningful status updates, blockers, requests for user action, final answers, and deliverables in plain English." in submitted
    assert submitted.split("\n\n", 1)[1].rstrip("\n") == expected.rstrip("\n")

    structured_prompt = 'The field "cost" must be the total.\n'
    mode_file.write_text("2\n")
    structured_submission = run(script, "exec", data=structured_prompt).stdout
    assert 'field "cost" must total' in structured_submission

    def token_count(value):
        stats = run("babeltele", "--stats", data=value).stderr
        return int(re.search(r"tokens (\d+) →", stats)[1])

    original = token_count(prompt) + token_count(structured_prompt)
    encoded = sum(
        token_count(value.split("\n\n", 1)[1])
        for value in (submitted, structured_submission)
    )
    summary = run("python3", report).stdout
    assert f"exec: 2 runs, {original} → {encoded} tokens, {original - encoded:+} saved" in summary
    assert "encode: 10 runs" in summary

    mode_file.write_text("invalid\n")
    rejected = run(script, "exec", check=False)
    assert rejected.returncode != 0 and not rejected.stdout
    mode_file.unlink()
    empty = run(script, "exec", data="", check=False)
    assert empty.returncode != 0 and not empty.stdout

    mode_file.write_text("3 chars\n")
    fake_codex.write_text(
        '#!/bin/sh\n'
        '[ "$#" -eq 4 ] && [ "$1" = exec ] && [ "$2" = -c ] && '
        """[ "$3" = 'model_provider="my_gateway"' ] && [ "$4" = - ] || exit 1\n"""
        'cat\n'
    )
    assert run(script, "exec", "-c", 'model_provider="my_gateway"').stdout == submitted

    failed_encoder = Path(temp) / "babeltele"
    failed_encoder.write_text("#!/bin/sh\nprintf 'encoder lost the literal'\n")
    failed_encoder.chmod(0o700)
    assert run(script, "encode", data=structured_prompt).stdout == structured_prompt

    failed_encoder.write_text("#!/bin/sh\nprintf 'partial output'\nexit 1\n")
    failed = run(script, "exec", "-c", 'model_provider="my_gateway"', check=False)
    assert failed.returncode != 0 and not failed.stdout
    assert "exec: 3 runs" in run("python3", report).stdout
    assert "pipe the text to the `encode` subcommand" in run(script, "hook").stdout
    assert "pipe the text to the `encode` subcommand" in run(script, "hook-subagent").stdout

print("BabelTele smoke checks passed.")

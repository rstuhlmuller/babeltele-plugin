"""Exercise the encoder, configured hooks, and Codex stdin handoff."""

import json
import os
from pathlib import Path
import subprocess
import tempfile

plugin = Path(__file__).resolve().parents[1] / "plugins" / "babeltele"
script = plugin / "babeltele-codex"
hooks = json.loads((plugin / "hooks" / "hooks.json").read_text())["hooks"]
prompt = "The configuration that you changed, which broke the application, must be restored.\n"

with tempfile.TemporaryDirectory(prefix="babeltele smoke ") as temp:
    env = {**os.environ, "XDG_CONFIG_HOME": temp, "PLUGIN_ROOT": str(plugin)}
    state = Path(temp) / "babeltele-codex"
    state.mkdir()
    mode_file = state / "mode"

    def run(*args, data=prompt, check=True):
        return subprocess.run(
            args, input=data, env=env, text=True, capture_output=True, check=check
        )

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

        for event in ("SessionStart", "SubagentStart"):
            envelope = json.dumps({"hook_event_name": event, "cwd": temp})
            command = hooks[event][0]["hooks"][0]["command"]
            guidance = run("/bin/sh", "-c", command, data=envelope).stdout
            assert f"`babeltele --level {level} --optimize {optimize}`" in guidance
            assert "Keep user-facing messages and deliverables in plain English." in guidance

    fake_codex = Path(temp) / "codex"
    fake_codex.write_text('#!/bin/sh\n[ "$#" -eq 2 ] && [ "$1" = exec ] && [ "$2" = - ] || exit 1\ncat\n')
    fake_codex.chmod(0o700)
    env["PATH"] = f"{temp}:{env['PATH']}"

    submitted = run(script, "exec").stdout
    assert "Keep user-facing messages and deliverables in plain English." in submitted
    assert submitted.split("\n\n", 1)[1].rstrip("\n") == expected.rstrip("\n")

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
    failed_encoder.write_text("#!/bin/sh\nprintf 'partial output'\nexit 1\n")
    failed_encoder.chmod(0o700)
    failed = run(script, "exec", check=False)
    assert failed.returncode != 0 and not failed.stdout

print("BabelTele smoke checks passed.")

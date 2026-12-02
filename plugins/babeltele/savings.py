"""Store and summarize local BabelTele token counts."""

import os
from pathlib import Path

STATE = Path(os.environ.get("XDG_STATE_HOME") or Path.home() / ".local/state")
HISTORY = STATE / "babeltele-codex" / "token-counts.tsv"


def record(operation, before, after):
    HISTORY.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    with HISTORY.open("a", encoding="utf-8") as history:
        history.write(f"{operation}\t{before}\t{after}\n")


if __name__ == "__main__":
    try:
        with HISTORY.open(encoding="utf-8") as history:
            totals = {operation: [0, 0, 0] for operation in ("exec", "encode")}
            for line in history:
                operation, before, after = line.split()
                total = totals[operation]
                total[0] += 1
                total[1] += int(before)
                total[2] += int(after)
    except FileNotFoundError:
        print("No BabelTele token counts recorded yet.")
    else:
        for operation, (runs, before, after) in totals.items():
            if runs:
                saved = before - after
                percent = f" ({saved / before:+.1%})" if before else ""
                print(f"{operation}: {runs} runs, {before} → {after} tokens, {saved:+} saved{percent}")

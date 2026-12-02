"""Keep explicit literals out of the lossy encoder."""

import re
import subprocess
import sys

from savings import record

LITERAL = re.compile(
    r"(?<!`)(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)"
    r"|(?m:^[ \t]*~~~[^\n]*\n.*?^[ \t]*~~~[ \t]*(?=\n|$))"
    r'|"(?:\\.|[^"\\\n])*"'
    r"|(?<!\w)'(?:\\.|[^'\\\n])*'(?!\w)"
    r"|“[^”]*”|‘[^’]*’",
    re.DOTALL,
)

STATS = re.compile(r"(?m)^babeltele: [^\n]* tokens (\d+) → (\d+) \([^\n]*\)\n?".encode())

operation = sys.argv[1]
command = ["babeltele", *sys.argv[2:], "--stats"]


def encode(text):
    return subprocess.run(
        command, input=text.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )


def input_tokens(result):
    stats = STATS.search(result.stderr)
    if result.returncode == 0 and stats:
        return int(stats[1])


source = sys.stdin.buffer.read().decode("utf-8")
prefix = "ZXQBT"
while prefix in source:
    prefix += "Z"
literals = []


def mask(match):
    marker = f"{prefix}{len(literals)}QXZ"
    literals.append(match.group())
    return marker


masked = LITERAL.sub(mask, source)
result = encode(masked)
sys.stderr.buffer.write(STATS.sub(b"", result.stderr))
if result.returncode != 0:
    sys.exit(1)

encoded = result.stdout.decode("utf-8")
marker_pattern = re.compile(fr"{prefix}([0-9]+)QXZ")
expected = [str(index) for index in range(len(literals))]
# A failed round trip must send the original prompt with all its literals.
if marker_pattern.findall(encoded) != expected:
    encoded = source
else:
    encoded = marker_pattern.sub(lambda match: literals[int(match[1])], encoded)
sys.stdout.buffer.write(encoded.encode())

if operation == "exec":
    body = encoded.rstrip("\n")
    encoded = body + "\n" if body else ""

if source and encoded:
    # Measure the restored text including any newline added by the CLI.
    before = input_tokens(encode(source) if literals else result)
    after = before if source == encoded else input_tokens(encode(encoded))
    if before is not None and after is not None:
        try:
            record(operation, before, after)
        except OSError as error:
            print(f"BabelTele could not record token counts: {error}", file=sys.stderr)

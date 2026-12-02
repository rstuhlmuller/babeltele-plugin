"""Keep explicit literals out of the lossy encoder."""

import re
import subprocess
import sys

LITERAL = re.compile(
    r"(?<!`)(?P<ticks>`+)(?!`).*?(?<!`)(?P=ticks)(?!`)"
    r"|(?m:^[ \t]*~~~[^\n]*\n.*?^[ \t]*~~~[ \t]*(?=\n|$))"
    r'|"(?:\\.|[^"\\\n])*"'
    r"|(?<!\w)'(?:\\.|[^'\\\n])*'(?!\w)"
    r"|“[^”]*”|‘[^’]*’",
    re.DOTALL,
)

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
result = subprocess.run(
    ["babeltele", *sys.argv[1:]], input=masked.encode(), stdout=subprocess.PIPE
)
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

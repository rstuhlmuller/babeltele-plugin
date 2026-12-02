---
name: token-savings
description: Report the token savings or increases BabelTele recorded when encoding Codex prompts and working notes.
---

Run `python3 <plugin-root>/savings.py`, where the plugin root is two directories above this skill's directory. Report the run count, original and encoded token totals, and net savings or increase for each operation with data. `exec` measures prompt compression before the wrapper adds its guidance. `encode` measures previews and notes encoded through the wrapper.

The report covers all recorded wrapper runs in the local state directory. Counts use BabelTele's tokenizer and may differ from model billing. Startup hooks, direct BabelTele CLI calls, and activity before tracking are outside the report. If history is missing, report that no counts have been recorded.

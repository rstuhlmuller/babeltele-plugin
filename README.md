# BabelTele for Codex

Compress stdin before sending a prompt to Codex CLI. Trusted startup hooks also run the offline BabelTele CLI to generate working-note guidance for Codex sessions and subagents. Routine narration uses BabelTele by instruction. Meaningful status updates, final answers, and deliverables stay in English.

## Install

Install Python 3 for the CLI wrapper. Put [BabelTele](https://github.com/lukaszgryglicki/babeltele#usage) on Codex's `PATH`. From the repository root on macOS or Linux:

```sh
codex plugin marketplace add .
codex plugin add babeltele@babeltele-local
```

In an interactive Codex session, use `/hooks` to review and trust the two BabelTele hooks. Start a new session to load the guidance. The repo marketplace is also available in the desktop app's Plugins Directory after a restart.

## Configure

Set one line in `${XDG_CONFIG_HOME:-$HOME/.config}/babeltele-codex/mode`:

| Value | Mode |
| --- | --- |
| `1` | Light. Keeps articles and punctuation. |
| `2` | BabelTele. Default when the file is absent. |
| `3` | Aggressive. Also drops clause commas and omissible relative pronouns. |
| `3 chars` | Aggressive with `-O chars`. Also disemvowels long words and can cost more tokens. |

```sh
mkdir -p "${XDG_CONFIG_HOME:-$HOME/.config}/babeltele-codex"
printf '3\n' > "${XDG_CONFIG_HOME:-$HOME/.config}/babeltele-codex/mode"
```

## Use

From the repository root, submit a prompt with:

```sh
./plugins/babeltele/babeltele-codex exec < prompt.md
```

BabelTele encodes locally and works with any model provider supported by Codex. The wrapper uses your Codex configuration by default and forwards options after `exec`. For example, to select a provider already configured as `my_gateway`:

```sh
./plugins/babeltele/babeltele-codex exec -c 'model_provider="my_gateway"' < prompt.md
```

Use `encode` in place of `exec` to preview the compressed text or encode a working note. The wrapper preserves quoted text and Markdown code spans. Put exact identifiers and commands in quotes or backticks. Compression of the surrounding prose is lossy.

The CLI wrapper compresses the input before Codex receives it. The desktop chat composer sends its original text. Session and subagent startup hooks instruct Codex to use BabelTele for reasoning and routine activity narration. Codex generates its own tool activity labels. Delivery of the instruction is deterministic. Codex keeps private reasoning outside the hook interface, so the plugin cannot verify whether the model followed it. [Codex hook reference](https://learn.chatgpt.com/docs/hooks)

## Token savings

Ask Codex to report BabelTele token savings with the bundled `token-savings` skill. It shows net savings separately for `exec` prompt bodies and `encode` runs. You can also run `python3 plugins/babeltele/savings.py` from the repository root.

The wrapper stores operation names and token counts in `${XDG_STATE_HOME:-$HOME/.local/state}/babeltele-codex/token-counts.tsv`. BabelTele's tokenizer provides estimates. The report covers wrapper runs recorded since tracking began.

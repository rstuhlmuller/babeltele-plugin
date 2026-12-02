<h1 align="center">BabelTele</h1>
<p align="center"><strong>Shorter working notes. Plain-English replies.</strong></p>
<p align="center"><a href="LICENSE">MIT license</a></p>

## Install

Paste this into your coding agent:

```text
Install BabelTele for me from https://github.com/rstuhlmuller/babeltele-plugin. Read INSTALL.md in that repo and follow the steps for this agent. Reuse my existing BabelTele encoder if it works. Preserve my current instructions and settings, verify encoding in this environment, and tell me if I need to trust hooks or restart.
```

[Manual installation for Codex and other agents](INSTALL.md)

## What it does

BabelTele compresses working notes, plans, and handoffs locally. Codex startup hooks load guidance automatically for sessions and subagents. Use the installed wrapper’s `encode` command to run the CLI on actual notes and handoffs. Other coding agents can load the same guidance from their instructions and run the encoder in their terminal.

## What changes

| Before | After |
| --- | --- |
| The configuration that you changed, which broke the application, must be restored. | cfg you changed, which broke app, must restored |

## Tune it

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

## Use with Codex

From the repository root, submit a prompt with:

```sh
./plugins/babeltele/babeltele-codex exec < prompt.md
```

BabelTele encodes locally and works with any model provider supported by Codex. The wrapper uses your Codex configuration by default and forwards options after `exec`. For example, to select a provider already configured as `my_gateway`:

```sh
./plugins/babeltele/babeltele-codex exec -c 'model_provider="my_gateway"' < prompt.md
```

Use `encode` in place of `exec` to preview the compressed text or encode a working note. The wrapper preserves quoted text and Markdown code spans. Put exact identifiers and commands in quotes or backticks. Compression of the surrounding prose is lossy.

The CLI wrapper compresses the input before Codex receives it. The desktop chat composer sends its original text. The session startup hook instructs the parent agent to use BabelTele for reasoning and routine activity narration, including the opening commentary and pre-tool announcements. The subagent startup hook instructs subagents to use BabelTele for all authored prose, including status reports and final handoffs to the parent. The parent writes user-facing updates and final answers in English. Codex generates its own tool activity labels. The hooks emit fixed instructions and the configured mode. The wrapper runs the local encoder on the actual text it receives. Codex keeps commentary and private reasoning outside the hook interface, so their use of BabelTele depends on the model following the instruction. [Codex hook reference](https://learn.chatgpt.com/docs/hooks)

## Token savings

Ask Codex to report BabelTele token savings with the bundled `token-savings` skill. It shows net savings separately for `exec` prompt bodies and `encode` runs. You can also run `python3 plugins/babeltele/savings.py` from the repository root.

The wrapper stores operation names and token counts in `${XDG_STATE_HOME:-$HOME/.local/state}/babeltele-codex/token-counts.tsv`. BabelTele's tokenizer provides estimates. The report covers wrapper runs recorded since tracking began.

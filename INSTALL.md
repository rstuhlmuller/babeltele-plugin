# Install BabelTele

## 1. Install the encoder

Run these steps where your agent executes shell commands. If `babeltele --help` works there, skip the build.

With Git and Rust/Cargo installed:

```sh
git clone https://github.com/lukaszgryglicki/babeltele.git
cargo install --path ./babeltele
```

Make sure the agent can find `babeltele` on its `PATH`. Cargo normally installs it under `$HOME/.cargo/bin`. See the upstream instructions for other platforms. [BabelTele encoder installation](https://github.com/lukaszgryglicki/babeltele#install)

## 2. Configure your agent

### Codex CLI and Desktop

Install Python 3 for the CLI wrapper. Run these commands on macOS or Linux:

```sh
codex plugin marketplace add rstuhlmuller/babeltele-plugin
codex plugin add babeltele@babeltele-local
```

From an existing checkout, you can use `codex plugin marketplace add .` in place of the first command.

Open an interactive Codex session, use `/hooks` to review and trust the BabelTele session and subagent startup hooks, then start a new session. Restart Desktop to refresh its Plugins Directory if needed.

### Claude Code, Cursor, Gemini CLI, OpenCode, Copilot, and other agents

Append the block below to your agent's existing persistent instructions. Use a personal instructions file or settings for all projects, or the project's instructions for a single repository. For agents without persistent instructions, paste the block into each new session.

| Agent | Where to add the instructions |
| --- | --- |
| Claude Code | `CLAUDE.md` |
| Cursor | User Rules or project `AGENTS.md` |
| Gemini CLI | `GEMINI.md` |
| OpenCode | `AGENTS.md` |
| GitHub Copilot | `.github/copilot-instructions.md` |
| Other agents | The agent's persistent instructions or rules |

```md
Use BabelTele for working notes, plans, and agent handoffs. Preserve literal code, commands, identifiers, and quotations. Encode longer working notes with `babeltele --level 2 --optimize tokens`. Keep user-facing messages and deliverables in plain English.
```

Start a new session to load the instructions. Agents without shell access can receive text you encode separately in a local terminal.

## 3. Verify

Run this in the agent's terminal and check that it prints a compressed sentence such as `cfg you changed must restored`:

```sh
printf '%s\n' 'The configuration that you changed must be restored.' |
  babeltele --level 2 --optimize tokens
```

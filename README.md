# Bossmiiz

Personal instructions and shared skills for Claude Code and Antigravity. Clone
this repository on a new machine and run the installer to restore the setup.

## What it installs

| Repository path | Installed to | Read by |
| --- | --- | --- |
| `ai-workflow/WORKFLOW.md` | `~/.config/ai-workflow/WORKFLOW.md` | Claude Code and Antigravity, through their entry files |
| `ai-workflow/pstack-compatibility.md` | `~/.config/ai-workflow/pstack-compatibility.md` | Claude Code and Antigravity, when pstack is selected |
| `skills/shared/<name>` | `~/.agents/skills/<name>` | Claude Code (via `~/.claude/skills/<name>`), Antigravity App/CLI directly, and Antigravity IDE (via `~/.gemini/config/skills/<name>`) |
| `entry/claude-CLAUDE.md` | a managed block in `~/.claude/CLAUDE.md` | Claude Code |
| `entry/antigravity-AGENTS.md` | `~/.gemini/config/AGENTS.md` (with `~/.gemini/AGENTS.md` symlinked to it) | Antigravity App, CLI, and IDE |
| `claude/hooks/pstack-user-only.py` | `~/.claude/hooks/pstack-user-only.py` | Claude Code, as a `PreToolUse` hook on `Skill` |
| `claude/statusline.sh` | `~/.claude/statusline.sh` | Claude Code, as the status line command |
| `claude/settings.json` | merged into `~/.claude/settings.json` | Claude Code |
| `antigravity/hooks.json` | merged into `~/.gemini/config/hooks.json` | Antigravity App, CLI, and IDE (`SessionStart` hook for pstack auto-update) |
| `antigravity/pstack-models.md` | `~/.gemini/config/pstack-models.md` | Antigravity pstack plugin (`session hook: off`) |
| `antigravity/bin/pstack-panel` | `~/.local/bin/pstack-panel` | Antigravity `arena` and `interrogate` cross-vendor panels |
| `antigravity/bin/pstack-agy-update` | `~/.local/bin/pstack-agy-update` | Antigravity `SessionStart` hook, keeps `~/.gemini/config/plugins/pstack` updated |
| `scripts/test_global_setup.py` | `~/.config/ai-workflow/test_global_setup.py` | you |

Two properties make this portable, and both are enforced by the checks:

- **One copy of every shared skill, with tool-only folders kept separate.**
  Shared skills live only in `~/.agents/skills/<name>` and are linked per skill
  into `~/.claude/skills/<name>` and `~/.gemini/config/skills/<name>`, so a
  shared method is edited in one place while Claude-only skills live directly in
  `~/.claude/skills/` and Antigravity-only skills live directly in
  `~/.gemini/config/skills/`.
- **No absolute paths in the repository.** Every reference to the shared
  workflow is stored as the placeholder `{{WORKFLOW_MD}}` (its directory as
  `{{WORKFLOW_DIR}}`) and rendered at install time: the import in
  `~/.claude/CLAUDE.md` becomes `@~/.config/ai-workflow/WORKFLOW.md`, the form
  Claude Code documents, and the directory becomes the destination user's
  real home. Nothing has to be hand-edited
  when the home directory changes.

pstack skills load only after a typed `/pstack:<skill>` or `/boss-mode`
command. `boss-mode` is written here, not vendored: it loads poteto-mode and
applies personal overrides, so it has no `UPSTREAM.md`. The hook
script enforces this: it blocks the Skill tool for pstack skills until the
session's transcript holds such a command. A hook is used because Claude
Code's `skillOverrides` setting does not apply to plugin skills.

`claude/settings.json` is a reference, not a replacement. The installer adds
the top-level keys and hook groups that `~/.claude/settings.json` lacks and
never changes a value that is already there, so settings Claude Code saves
later, such as a per-model effort level, do not count as drift.
`skipDangerousModePermissionPrompt` is left out on purpose: it records a
consent that each machine should give itself. The hook and status line
commands assume the default `~/.claude` directory.

`statusline.sh` prints one line under the prompt: plan, model, effort, a
context-window bar, and the 5-hour and 7-day usage with their reset times. It
reads the JSON that Claude Code passes on stdin and needs `jq`. The reference
settings call it directly. A machine whose `statusLine` already points
elsewhere keeps its value.

`handoff` and `improve-codebase-architecture` are explicit-invocation only:
use `/handoff` or `/improve-codebase-architecture`. Their invocation metadata is
preserved during installation. Codex and Orca support was removed on 2026-12-10;
the two skills' unused upstream `agents/openai.yaml` files were deleted on 2026-12-14.

## Install

```sh
git clone <this repository> bossmiiz && cd bossmiiz
python3 scripts/install.py --dry-run     # see exactly what would change
python3 scripts/install.py
```

The installer refuses to touch anything that already exists and differs; rerun
with `--upgrade` to replace conflicting paths in place without creating backups.
Re-running on an already-installed machine is a no-op, and merging the entry
block preserves whatever else `~/.claude/CLAUDE.md` contains.

Upgrading an older installation also retires definitions this setup no longer
ships: `--dry-run` lists them as `REMOVE`, and `--upgrade` deletes each one in
place so a stale skill or role is not left behind for Claude to offer.

Useful flags: `--home` for a relocated or test installation, and
`--workflow-dir`, `--shared-skills-dir`, `--claude-home`, `--gemini-home`, and
`--local-bin` when a directory is not the default.

## Verify

```sh
python3 scripts/test_global_setup.py -v                 # the installed machine
python3 scripts/test_global_setup.py --repo . -v        # …and that it matches this checkout
```

Needs Python 3.11 or later and PyYAML.

The checks are read-only and cover the shared workflow's reachability from
the entry files, unrendered placeholders, skill metadata and local links,
Claude and Antigravity IDE symlinks, explicit-only invocation, the pstack hooks
and scripts, `settings.json`, the status line script, removal of retired Goal
skills, agent roles and the Codex and Orca installs, and the vendored SHA-256
provenance digests.

These checks cannot prove Claude Code loaded the files. Finish with a fresh
session on an unrelated project: ask it to list the instruction and
skill source paths it really loaded, confirm the shared workflow is there and
that no other project's rules leaked in, then repeat on a project that has a
same-name skill and ask which source it selected. Record the tool version,
project, observed paths and result. Do not mark an unexecuted case passed.

## Move to another machine

1. Clone this repository and run the installer. That covers steps that used to
   be manual: copying skills, creating Claude's symlinks, rewriting the home
   prefix, and merging the entry file.
2. Install the Claude Code version you intend to use, then check its available
   models. Preserve intentional model choices; if a configured model is
   unavailable, report that limitation rather than silently substituting one.
3. Run both verification passes above.

Credentials, account state, project trust settings and conversation history are
deliberately not in this repository. Do not copy a whole `~/.claude` profile
between machines.

## Attribution

MIT licensed; see `LICENSE`. The shared workflow is original to this repository.
The shared skills are vendored with their own licenses and `UPSTREAM.md` provenance preserved:
`test-driven-development` from [`obra/superpowers`](https://github.com/obra/superpowers),
`diagnosing-bugs`, `handoff`, and `improve-codebase-architecture` from
[`mattpocock/skills`](https://github.com/mattpocock/skills),
and `grill-me`, `deslopify`, `junior-to-senior` and `last-20-percent` from
[`juliusBrussee/skills`](https://github.com/juliusBrussee/skills). Each carries
local adaptations documented in its own `UPSTREAM.md`; the recorded digests are
checked on every run.

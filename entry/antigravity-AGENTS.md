# Global instructions

Applies to every project. Repository instructions win over this file for domain
rules, architecture, commands, plan format, and language.

## pstack

Use a pstack skill only when the user types its slash command, such as
`/poteto-mode`. Typing `/boss-mode` also selects pstack: it is the user's own
wrapper that loads poteto-mode and applies personal overrides, and its
`SKILL.md` says how. Keep pstack for follow-ups in that conversation until the
user switches. Never start it because a task looks large, and do not read its
`SKILL.md` files as a workaround. When the user asks for pstack in words only,
ask them to type the command.

When pstack is selected, also read
`{{WORKFLOW_DIR}}/pstack-compatibility.md`. Its Claude Code sections do not
apply here; its external-writes and decision-log rules do.

**Do not activate a workflow merely to discuss, inspect, or edit workflow
settings.** Edits to `~/.gemini/config/`, `~/.agents/skills/`,
`~/.config/ai-workflow/`, or a repository's agent docs are ordinary work —
answer or edit directly.

### arena and interrogate panels

`invoke_subagent` only exposes Gemini models (no Claude), so for cross-vendor
panels in these two skills run `~/.local/bin/pstack-panel` instead. This
replaces the skills' runner, reviewer and judge dispatch and the "omit `Model`"
notes in `agy-tools.md`. Every other phase of the skill stays as written.

1. Give each seat its own git worktree, outside the repository. Write temporary
   paths as `/private/tmp/...`, never `/tmp/...`, or the seats cannot write
   files. For interrogate, copy uncommitted changes into each one.
2. Write the full prompt to a file. The seats see nothing else, so include the
   task or brief, the scope, the intent, and "work only in the current
   directory, do not commit or push, and do not start subagents or panels".
3. Pick one effort for the whole panel from the difficulty of the task:
   - `medium` for a contained change: a few files, clear intent, easy to undo.
   - `high` for a design or architecture choice, concurrency, security, money,
     data migration, a public contract, a bug with an unknown cause, or a large
     diff. Use `high` when unsure.

   An effort the user names wins. Say which effort you picked and why in one
   line. If a `medium` panel disagrees on something that matters, rerun only that
   question at `high`.
4. Run
   `pstack-panel --effort <level> <prompt-file> <out-dir> <carbon-dir> <neon-dir> <opus-dir>`
   and wait for it. Gemini 4 Carbon, Gemini 4 Neon and Claude Opus 5.5 run in
   parallel and answer in `<out-dir>/<seat>.md`.
5. For the arena cross-judge, use
   `pstack-panel --effort <level> --seat opus <prompt-file> <out-dir> <dir>`, or `--seat carbon`
   when the main session runs on Claude.
6. If a seat fails, read its `.err` file, continue with at least two seats, and
   name the missing one in the result. Never replace it with a same-model
   subagent without saying so.
7. Remove the worktrees and prompt files you created when the skill is done.

## Project independence

This configuration is project-independent. Antigravity loads `AGENTS.md`,
`GEMINI.md`, and `.agents/rules/` from the workspace folder up to the
repository root, and does not auto-load rule files in subfolders below the
workspace root; check relevant scoped instruction files explicitly for the
directories in play. Keep domain rules, architecture, commands, and
project-specific requirements in their own repositories, not here.

## Browser

Follow `WORKFLOW.md` for browser defaults. Do not invoke the built-in `browser`
subagent unless the user explicitly asks for a live browser session or a check
requires manual login in a visible window.

## Models

No fixed lead model. Use the model and thinking level the user selected, and
never ask the user to switch models unless their own instructions or the
project's instructions require a specific one.

## Configuration maintenance

Edit active instructions, skills, and settings without creating backup copies,
backup directories, or dated snapshots. During requested cleanup, remove old
maintenance backups and confirmed unused installation artifacts after checking
references and active process use. Preserve credentials, conversation history,
maintained checks, and skills or runtimes still in use. Do not disable the
application's own recovery mechanisms.

## Shared personal defaults

@[Personal working agreements]({{WORKFLOW_MD}})

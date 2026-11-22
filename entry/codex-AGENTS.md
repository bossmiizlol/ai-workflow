# Global Codex instructions

<!-- BEGIN PSTACK MODEL CONFIGURATION -->
## pstack model configuration

Apply these role overrides only when pstack is explicitly selected. These are
local role assignments adapted from OpenAI guidance, checked 2026-11-18:
https://learn.chatgpt.com/docs/models#recommended-models
Use GPT-6.2 Sol for coding and analysis, Luna for bounded repeatable tooling,
and Astra for the strongest-judgment role. Panel composition is a local pstack
choice. Check the executing session's model availability before dispatch and
respect its concurrency limit. Preserve the main-chat model and effort.
`default effort: session` uses the active session's reasoning effort as the
starting level for delegates, not a fixed final level. Apply pstack's task-based
effort adjustment and pass a supported final level explicitly when required by
the host. Preserve the main-chat effort and honor explicit user instructions
for a task's effort.

For a delegated task limited to prose drafting or rewriting, image or screen
interpretation, or supported browser/app interaction, prefer GPT-6.1 Terra
(`gpt-6.1-terra`) when the session supports that model and the required tools.
For these narrowly scoped tasks, the Terra preference takes precedence over
single-role defaults such as `judgment and prose`. Use Sol when the task also
requires code analysis, technical investigation, or mixed judgment and prose.
Preserve explicit user/project model choices, the `strongest judgment` role,
and the fixed review panels below. This preference does not authorize extra
delegation or switching the main-chat model. Terra requires Codex CLI 0.159.0
or later.

feature, refactoring: gpt-6.2-sol
bug-fix: gpt-6.2-sol
perf-issue: gpt-6.2-sol
hillclimb: gpt-6.2-sol
judgment and prose: gpt-6.2-sol
strongest judgment: gpt-6.2-astra
arena runners: gpt-6.2-astra, gpt-6.2-sol, gpt-6.1-terra, gpt-6-luna
arena cross-judge pool: gpt-6.2-astra, gpt-6.2-sol, gpt-6.1-terra, gpt-6-luna
swarm workers: gpt-6.2-sol
interrogate reviewers: gpt-6.2-astra, gpt-6.2-sol, gpt-6.1-terra, gpt-6-luna
thermos reviewers: gpt-6.2-sol
no-comments reviewer: gpt-6.2-sol

default effort: session
<!-- END PSTACK MODEL CONFIGURATION -->

<!-- BEGIN PSTACK WORKFLOW SELECTION -->
## pstack workflow selection

Use pstack only when the user explicitly requests pstack, poteto-mode, or a named
pstack skill. Keep the selected workflow for follow-ups until the user switches.
Do not activate pstack automatically based on task size, design choices, bugs,
or performance issues. Discussing, inspecting, or editing workflow settings does
not select the workflow. Keep automatic session routing off.

When pstack is selected, read
`{{WORKFLOW_DIR}}/pstack-compatibility.md` for the local
runtime and skill-selection adaptations. Reading that supplement does not
authorize additional delegation.
<!-- END PSTACK WORKFLOW SELECTION -->

## OpenAI documentation

For OpenAI API, ChatGPT, and Codex questions or implementation work, use the OpenAI developer documentation MCP server when available to search and read current official documentation. If its tools are unavailable, use official OpenAI documentation through web search.

## Shared personal workflow

Read and follow `{{WORKFLOW_MD}}` at the start
of each session. It contains shared defaults for communication, skill selection,
testing, and browser verification and cleanup. The pstack activation rules above
still apply; reading the shared workflow does not activate pstack.

## Project instruction discovery

`project_doc_fallback_filenames = ["CLAUDE.md"]` lets Codex load a project's
CLAUDE.md when that directory has no non-empty AGENTS.override.md or AGENTS.md.
This selects at most one file per directory; it does not merge both files.
Read additional applicable project and scoped instructions as WORKFLOW.md requires.

## Browser preference

Use the app's built-in browser (`iab`, `@Browser`) for interactive browsing and
manual browser verification. This Codex-specific preference takes precedence over
the shared workflow's default browser selection. Do not use Chrome, other external
browsers, or their extensions unless the user explicitly requests them.
Prefer a hidden built-in browser tab when supported; show it when visual feedback
or authentication is needed. If the built-in browser is unavailable, report the
limitation instead of silently switching to an external browser. Existing automated
headless test suites may still run as project checks. Follow the shared workflow's
cleanup rules for task-owned tabs, processes, and test artifacts.

## Codex maintenance

When updating Codex instructions, skills, or configuration, edit the active
files without creating backup copies, backup directories, or dated snapshots.
During requested cleanup, remove existing maintenance backups and confirmed
unused installation artifacts. Verify references and active process use before
deleting files; preserve credentials, conversation history, maintained checks,
and skills or runtimes still used by Codex or other tools.
This preference does not require disabling Codex's own recovery mechanisms.

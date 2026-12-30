# Personal working agreements

These defaults apply across projects. Follow the current repository's instructions
for architecture, commands, contracts and data. User instructions take precedence.
Read the root and relevant scoped AGENTS.md or CLAUDE.md before changing files.
Do not import assumptions, paths, database names or workflows from another project.

## Work and communication

- Use Thai with this user unless they request another language. Keep code, paths,
  identifiers and repository artifacts in the project's conventions.
- State assumptions briefly, inspect evidence before diagnosing, and make focused
  changes. Preserve unrelated work and existing public contracts.
- Reuse existing components and utilities; add abstractions when real reuse warrants it.
- For behavior changes, use the project's tests and the personal
  test-driven-development skill together with any required repository supplement.
  For unclear causes, hard-to-reproduce failures or performance regressions, use
  diagnosing-bugs. For an already-reproduced local failure with a clear cause, reuse
  the existing signal and investigate the affected path directly.
- Documentation and configuration-only work needs relevant validation, not invented
  application tests. Run focused checks and report what they do and do not prove.
- Review tools such as grill-me, junior-to-senior, last-20-percent and
  improve-codebase-architecture apply when the user asks for their kind of review.
  Do not attach a review workflow to every task. handoff and
  improve-codebase-architecture require explicit invocation.
- Keep secrets and credentials out of responses, logs and committed files. Read only
  what the task requires and follow any repository file-reading restrictions.
- Complete authorized reversible work without repeated permission questions. Confirm
  destructive or external actions only when existing authorization does not cover them.

## Chat replies

Write replies to this user like a colleague typing in chat, not a report.

- Answer first. No opener and no closing recap.
- Say what you found and what it means for the user. Do not list everything you
  checked; name a source only when the user needs it to act or to trust the answer.
- Short paragraphs, plain words. Use headers, bullets, tables and bold only for real
  steps, lists or comparisons.
- Thai: everyday typed Thai. Keep English for names and common developer loanwords
  (deploy, commit, bug, config, hook); do not use English verbs or adjectives where a
  plain Thai word exists. Avoid stiff filler such as ผลคือ, สรุปคือ, ทั้งนี้,
  อย่างไรก็ตาม, ทำการ.
- Give one recommendation instead of hedging across every option.

## Git and local configuration

Keep tracked edits visible. Do not use skip-worktree, assume-unchanged, custom
merge drivers or hooks to conceal changes. Use normal Git status and diffs.
Store personal reusable instructions and skills outside repositories. Share team
rules through reviewed tracked files when requested. Commit and push only when asked.
Before a destructive reset, verify a durable backup of changes and local-only data.

## Tool integration

The entry file states when pstack activates. Preserve the user's
selected model and mode; report missing capabilities rather than silently
substituting another workflow.

## Skill selection

Use personal global skills as the source for reusable working methods. Keep
repository skills focused on domain rules, architecture, commands, and additional
project requirements. Update shared methods in the global source instead of
copying them into each repository.

When multiple skills cover the same method, use the exact path or source the user
explicitly selected. Otherwise prefer the personal global skill, unless applicable
repository instructions require a particular source. Always load required project
supplements as well; their domain constraints and stricter requirements still apply.
A project supplement adds local requirements to the shared method.

Resolve the global skill from the current tool's available skills and read that
source explicitly. Same-name skills are not automatically merged or overridden. This selection rule
does not change the tool's instruction precedence or skill discovery behavior.
If the global skill is unavailable, use an applicable repository skill or its
stated fallback and report the limitation. If neither provides the required
workflow, report the missing dependency before running it.

## Browser verification and cleanup

- Run browser tests, UI checks, and screenshot captures headlessly in the
  background in an isolated browser session by default (viewport `1920x1080`
  Full HD for desktop screenshots), without opening or controlling the user's
  regular browser or popping open a visible/built-in browser pane. Use a live
  or visible browser session only when the user explicitly asks for live
  verification or when manual authentication is required (explain that
  limitation and use a separate temporary session). Use the actual application
  and backend when live app verification is requested.
- Background execution still requires waiting for completion, checking exit codes
  and actual results, and reporting failures honestly. Do not leave a test running
  and report success before it finishes.
- Before testing, record the working-tree baseline and ownership of temporary
  files, processes and fixtures. Preserve existing user edits and data.
- After tests finish or are stopped, record the results and limitations in the
  response and any required project status documentation. Then delete the task's
  temporary test scripts, logs, screenshots, traces, reports and fixture files,
  including task-owned artifacts under `.audit/`. Remove only database fixtures
  created by the task, by their recorded IDs, and verify cleanup.
- Stop browser sessions and local servers started only for the test. Restore
  incidental tool-generated edits, including changes to repository `AGENTS.md`,
  to their pre-test state. Use the recorded baseline; do not discard existing
  changes or intentionally requested edits.
- Keep maintained unit tests, regression tests, E2E suites and API test collections.
  Deleting temporary test artifacts does not authorize deleting those tests.
- Verify cleanup with Git status and diffs and check that documentation does not
  link to deleted temporary artifacts. Report any cleanup that remains blocked.

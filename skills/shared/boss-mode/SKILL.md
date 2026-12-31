---
name: boss-mode
description: The user's own name for pstack's poteto-mode, with personal overrides that keep small tasks light, keep connector writes gated in every subagent, and keep the user's chat style. Use only when the user types /boss-mode.
disable-model-invocation: true
---

# Boss mode

Typing `/boss-mode` selects pstack exactly as typing `/poteto-mode` does. Load
poteto-mode, then apply the overrides below. Where an override and poteto-mode
disagree, the override wins. Everything else in poteto-mode stands.

## Load poteto-mode

- Claude Code: invoke the `pstack:poteto-mode` skill with the Skill tool.
- Antigravity: read
  `~/.gemini/config/plugins/pstack/skills/poteto-mode/SKILL.md` and
  `~/.gemini/config/plugins/pstack/skills/poteto-mode/references/agy-tools.md`
  in full.

Then read the `pstack-compatibility.md` file that your global instructions name
for pstack. If poteto-mode cannot be loaded, say so and stop. Do not rebuild it
from memory.

## Overrides

### Small tasks stay small

Use poteto-mode's playbooks, todolist, and review gates only when a task meets
at least one of these:

- it touches more than one file, or changes a signature other files call
- it involves a design or architecture choice
- it is a bug whose cause is not yet known, or a performance issue
- it is long or unattended work

Any other task is small: a question, a one-line edit, or a contained change to
one file with an obvious test. For a small task, skip the playbook, the
todolist, and the principle reads. Do the work directly, verify it on the real
artifact, and report what you ran.

Read a principle's leaf skill only when you apply that principle to a decision.
Do not read leaves in advance.

### Connector writes stay gated in subagents

Subagents read `worker.md`, which tells them never to ask a person a question.
They do not see the compatibility file. So every subagent or worker kickoff
carries this line right after the `worker.md` line:

> Do not create, edit, transition, or comment on Jira issues, create or update
> Confluence pages, or post or reply in chat or mail. If the task needs such a
> write, leave it undone and list it in your report.

Make each held write yourself only when the user named it in their own request.
Otherwise ask the user, or list it as held in the final report.

### Replies follow the user's chat style

Write replies by the chat-reply rules in the user's global instructions, in the
user's language. Those rules replace poteto-mode's "Writing the reply" section.
Use headers, lists, or tables when the content really is steps, a list, or a
comparison.

Do not name principles in the reply. Name one only when it changed a decision
the user would otherwise question, and say what it changed.

### Spend tokens on purpose

Do the work in the main thread unless it splits into independent parallel
parts, or its bulk would flood the context. Run `arena` or `interrogate` panels
only when the user asks for one, or when a design choice would be costly to
undo. Say why the panel earns its cost.

# Personal pstack compatibility

Applies when the user selects pstack by typing a command the entry file names,
such as `/pstack:<skill>` or `/boss-mode`; on Claude Code a hook enforces that
rule. Keep this supplement outside plugin caches so marketplace updates preserve
it. It adapts runtime
mechanics; the installed pstack skills still define their workflows. Resolve
conflicts in favor of explicit user requirements and applicable instruction
precedence.

## Runtime capabilities

Treat the tools and agent definitions exposed in the current session as the
source of truth. Plugin tool mappings are guidance, not proof of availability.
Use a structured user-input tool when it is available and permitted in the
current mode; otherwise ask in text. Check current agent status and use the
supported wait, follow-up, or interrupt operation for the intended action. Use
available task tracking, or the playbook's local checklist fallback.

Use the delegation tool the session actually exposes; on Claude Code that is
the `Agent` tool. Pass only parameters in its exposed schema. pstack asks for
`run_in_background: true`, but some Claude Code surfaces, such as the desktop
app, always run subagents in the background and expose no such parameter; omit
it there. Wait for completion before using
an agent's final result. Follow the host's context-inheritance and model-override
constraints, and its concurrency limit. Tool availability alone does not authorize
delegation; follow the user's request and applicable session instructions.

## Overlapping skills

When pstack is selected, use pstack's own skill for a method it covers, even
when a personal global skill covers the same method. This replaces the shared
"prefer the personal global skill" rule for that task only. Current overlaps:
`pstack:tdd` over `test-driven-development`, `pstack:unslop` over `deslopify`,
`pstack:interrogate` over `junior-to-senior`, and `pstack:thermo-nuclear-review`
over `differential-review`. Global skills with no pstack
equivalent (`diagnosing-bugs`, `grill-me`, `handoff`, `last-20-percent`,
`improve-codebase-architecture`) stay available under their usual triggers.

## Models and delegation

Preserve the user's selected lead model and effort. For delegates, explicit user
or project requirements take precedence over pstack defaults. Otherwise use
pstack's role defaults and runtime mapping only for models available in that
session; example model names do not establish availability. Do not silently
substitute for an unavailable required model or independent-review capability.
Use a compatible supported alternative when the existing instructions allow it,
or report the specific limitation before dependent work.

Check restrictions on model overrides and inherited context before spawning.
Keep independent reviewers separate from implementation context. Pass this
supplement and applicable personal/project instruction paths in delegate packets.

On Claude Code a `fork` subagent inherits the lead's full context, model and
effort, and ignores a model override. To give a role its own model, spawn a
fresh agent and send a self-contained task with the relevant file paths,
constraints, and validation requirements. For `default effort: session`, leave
the `Agent` tool's effort parameter unset so the delegate keeps the session's
level. Never infer the active effort from `settings.json` defaults or a
previous turn.

The resolved session effort is a delegate's starting level, not a fixed final
level. Apply pstack's task-based effort adjustment within the selected model's
supported levels, then pass the final effort explicitly when the host requires
it. Honor explicit user instructions for a task's effort. These adjustments
never change the lead's model or effort.

## External writes

pstack's Autonomy section lets external actions such as team chat posts and
ticket updates proceed without asking. This supplement narrows that. Ask before
any write that leaves the machine through a connector or MCP tool: creating,
editing, transitioning or commenting on a Jira issue, creating or updating a
Confluence page, and posting or replying in a chat or mail tool. Reads need no
question. A session override such as "going to bed" or "don't stop" keeps the
work going but does not grant these writes; only the user naming the write in
their own request does. During an unattended run, hold the write, finish the
rest, and list what was held in the final report. Pass this rule in delegate
packets.

## Decision logs

A decision log that `show-me-your-work` keeps, `decisions.tsv` or
`.audit/<task-slug>.tsv`, is a deliverable the user audits, not a temporary test
artifact. The shared cleanup rule for task-owned artifacts under `.audit/` does
not cover it. Keep the log until the user has read it and says it can go, and
name its path in the final report.

## Maintenance

For Claude Code, check for a repository-root `.claude/pstack-models.md`
before applying the Claude user sheet. The Claude Code hook supports this
project-level replacement from pstack 0.9.134 onward.
Do not modify vendor cache files to apply these adaptations. After updating the
plugin, compare its runtime mapping with current tool schemas and remove local
adaptations that are no longer needed. Check named skill dependencies when a
playbook needs them; installation alone does not establish their availability.

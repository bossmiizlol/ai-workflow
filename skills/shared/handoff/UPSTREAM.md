# Upstream provenance

Vendored from
[`mattpocock/skills`](https://github.com/mattpocock/skills/tree/b2fb44151ea2afdfc7a15b5928eff495285e2dc4/skills/productivity/handoff)
at commit `b2fb44151ea2afdfc7a15b5928eff495285e2dc4`, MIT licensed;
see `LICENSE`. This is the recorded vendoring baseline, not a claim of latest upstream.

Installed on 2026-09-18. The current upstream baseline was reconciled on
2026-12-08; earlier local adaptations are retained.

Local adaptation on 2026-09-18: suggested skills include their source paths and
invocation syntax, with unavailable dependencies reported explicitly.
`disable-model-invocation: true` keeps the skill user-invoked only (`/handoff`).
On 2026-10-18 the setup became Claude Code only: the Codex invocation syntax and
upstream `agents/openai.yaml` were removed. On 2026-11-01 Codex support returned:
`agents/openai.yaml` is installed again with `allow_implicit_invocation: false`,
and `~/.codex/AGENTS.md` points at the shared workflow. On 2026-12-10 Codex
was removed again: the setup serves Claude Code only, `test_global_setup.py`
checks the Claude entry file, and the unused `agents/openai.yaml` was deleted on 2026-12-14
from the installation and the source checkout.

- Recorded upstream `SKILL.md` SHA-256: `b6976f8159ee2d55c4810f955bbf6e16183c80ffcaff6f9627c0d7b6fa96fb05`
- Installed `SKILL.md` SHA-256: `bc71f2667c3a733d35e29c584f9484fbe5629f0937e8b0766a238fda6991b468`
- Copyright (c) 2026 Matt Pocock

To update, retrieve the source at an explicitly chosen upstream commit, compare it
with this installation, and record the new baseline and installed digests. Run
`python3 ~/.config/ai-workflow/test_global_setup.py -v`
to check the installed digest and file connections; this does not check upstream freshness.

## Upstream reconciliation — 2026-10-26

Baseline advanced to `5beb35b040e3de97e54fa9e386d7e42d15c295c2`. Only upstream SKILL.md changed
since the previous baseline. Adopted explicit OS temporary-directory resolution while preserving the local
description, suggested-skill source paths, invocation syntax and explicit-only metadata.

## Upstream reconciliation — 2026-12-08

Baseline advanced to `b2fb44151ea2afdfc7a15b5928eff495285e2dc4` (upstream HEAD, 2026-12-07). Only upstream
SKILL.md changed since the previous baseline, by one paragraph: the document starts
with the date and time it was written and tells the next agent to check branches,
PRs and issues before acting on its claims. Adopted verbatim. The local description,
suggested-skill source paths, invocation syntax and explicit-only metadata are unchanged.

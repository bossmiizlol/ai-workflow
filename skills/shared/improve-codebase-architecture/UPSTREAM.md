# Upstream provenance

Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/tree/7abba51febbd2ba636a1b9198192ab673f650af2/skills/engineering/improve-codebase-architecture)
at commit `7abba51` (2026-12-27). Installed 2026-09-20. MIT licensed; see LICENSE.
This is a pinned vendoring baseline, not an automatic-update subscription.

- Recorded upstream `SKILL.md` SHA-256: `8617e4fe3fcbf5d5bcdd21999165cf72573c25b61e545779c84acdd76c8309f2`
- Installed `SKILL.md` SHA-256: `df32a199c1ae6cf9a80039b35d3e3d5e78c120da7164be291ae8a165d72500da`
- Installed `HTML-REPORT.md` SHA-256: `ca17b187f2052940061575b9b589c0aa733458fa172e574ee03d0ebeca1e3589`

Local adaptations:

- Report-first survey with optional discussion after candidate selection; no
  automatic production, domain-document or issue-tracker changes.
- Repository-specific document discovery, file restrictions and established vocabulary.
- Tool-neutral exploration without mandatory agents or external skill dependencies.
- Evidence, tradeoffs, regression criteria and a legitimate no-refactor outcome.
- Offline inline CSS/SVG report, escaped source content, responsive accessibility
  and explicit static/visual verification boundaries.
- Output location follows user/host requirements, otherwise the OS temporary directory.
- Preserved upstream explicit-only invocation in Claude metadata; updated the
  description to match the adapted survey behavior. Upstream `agents/openai.yaml`
  (Codex metadata) was removed on 2026-10-18 when the setup became Claude Code only,
  and reinstated on 2026-11-01 with `allow_implicit_invocation: false` when Codex
  support returned alongside `~/.codex/AGENTS.md`. Codex was removed again on
  2026-12-10; the unused file was deleted on
  2026-12-14 from the installation and the source checkout.

For updates, choose an upstream commit, review its changes against these adaptations,
retain the license and record new digests. Run the global setup validator and the
skill-creator validator; neither alone proves behavior in a fresh agent session.

## Upstream reconciliation — 2026-10-06

Baseline advanced to `4588b32ecab9ecc9fc8cc6b6c5e7d675b6004b0d`. Compared all files in
the upstream skill directory; SKILL.md is the only changed upstream file.
Supporting resources and licenses are retained.

Upstream changed its domain-document references from CONTEXT.md to GLOSSARY.md.
The installed skill continues to discover the actual project glossary and now
states the filename-independent rule without singling out an old filename.
The report-first workflow and explicit-only invocation remain unchanged.

## Upstream reconciliation — 2026-11-01

Baseline advanced from `4588b32ecab9ecc9fc8cc6b6c5e7d675b6004b0d` to `4ae2317`
(upstream HEAD, 2026-10-31). Compared all files in the upstream skill directory;
SKILL.md is the only changed file, in one line (commit `7739eae`, 2026-10-29):
the exploration sub-agent must start with a fresh context window, not a fork.
Adopted as a rule for the optional, separately authorized delegate: start it with
a fresh context window so it does not inherit this conversation's conclusions.
Direct exploration by default, report-first output and explicit-only invocation
are unchanged.

## Upstream reconciliation — 2026-12-08

Baseline advanced from `4ae2317` to `b2fb441` (upstream HEAD, 2026-12-07). SKILL.md is
the only changed file in the upstream skill directory: the grilling loop now loads
the upstream `domain-modeling` skill together with `grilling`. Not adopted, because
this installation requires no grilling, domain-modeling or tracker skill and keeps
decisions in the report. The installed SKILL.md and HTML-REPORT.md are unchanged.

## Upstream reconciliation — 2026-12-16

Baseline advanced from `b2fb441` to `257dd28` (2026-12-14, the newest upstream commit
on this skill's path). SKILL.md and HTML-REPORT.md changed upstream in four lines:
they now name the `codebase-design` skill instead of a `/codebase-design` slash
command. Nothing to adopt, because the installed files never referred to that
command and require no codebase-design skill. The installed SKILL.md and
HTML-REPORT.md are unchanged.

## Local edit — 2026-12-18

`/doctor prompt-audit` flagged four sentences in SKILL.md that only described
differences from upstream: no Goal or delegation request, no separate
codebase-design, grilling, domain-modeling or tracker skill, no automatic
CONTEXT.md, and no mandatory issue-tracker pipeline. They named things the
skill never defines, so they were removed. The rules beside them still hold:
delegate only when separately authorized, and edit a glossary, ADR, spec or
issue only when the user separately authorizes it. HTML-REPORT.md is unchanged.

## Upstream reconciliation — 2026-12-30

Baseline advanced from `257dd28` to `7abba51` (2026-12-27, the newest upstream commit
on this skill's path). Only HTML-REPORT.md changed: the report no longer sets
Mermaid's `securityLevel: "loose"`. Nothing to adopt, because the installed report
uses inline SVG and never loads Mermaid. SKILL.md is unchanged upstream. The
installed SKILL.md and HTML-REPORT.md are unchanged.

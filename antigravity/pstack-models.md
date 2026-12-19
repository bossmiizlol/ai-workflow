# pstack model configuration

Every role inherits the main session's model by default, so no role lines are
listed here (listing them causes pstack's SessionStart hook to inject a system
message on every session even when `session hook: off`). For arena and
interrogate cross-vendor panels, AGENTS.md runs pstack-panel instead.

session hook: off

"""PreToolUse hook for Skill: block pstack skills until the user types a /pstack: command.

/boss-mode counts as one: it is the user's own wrapper around pstack:poteto-mode.

Once the user has typed one in the session, pstack skills may call each other.
Typing the command loads the skill without the Skill tool, so it is never blocked.
Claude Code writes the transcript asynchronously, so a command typed this turn can
be missing at first; the hook rereads it for a moment before blocking.
Exit 2 blocks the call and shows stderr to Claude. Errors also block.
"""
import json
import re
import sys
import time

TYPED = re.compile(r"\s*(?:<command-message>.*?</command-message>\s*)?<command-name>/?(?:pstack:|boss-mode</command-name>)", re.S)

REREAD_DELAYS = (0, 0.5, 1)  # seconds


def user_selected_pstack(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            if "<command-name>" not in line:
                continue
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain"):
                continue
            content = (entry.get("message") or {}).get("content")
            # Tool results are never plain text blocks, so quoted tags in them do not count.
            texts = [content] if isinstance(content, str) else [
                b.get("text", "") for b in content or [] if b.get("type") == "text"
            ]
            if any(TYPED.match(t) for t in texts):
                return True
    return False


def main():
    try:
        call = json.load(sys.stdin)
        skill = str(call.get("tool_input", {}).get("skill", "")).lstrip("/")
        if not skill.startswith("pstack:"):
            return 0
        for delay in REREAD_DELAYS:
            time.sleep(delay)
            if user_selected_pstack(call["transcript_path"]):
                return 0
    except Exception as err:
        print(f"pstack-user-only hook failed: {err}", file=sys.stderr)
        return 2
    print(
        f"{skill} is user-invoked only. Do not read its SKILL.md as a workaround. If the user "
        f"asked for pstack, ask them to type /{skill}; otherwise continue without it.",
        file=sys.stderr,
    )
    return 2


sys.exit(main())

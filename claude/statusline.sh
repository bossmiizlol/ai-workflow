#!/bin/bash
# Status line: ◆ plan │ ◆ model │ effort │ ctx bar % │ 5h % │ 7d %
input=$(cat)
[ -n "$STATUSLINE_DEBUG" ] && printf '%s' "$input" > "${TMPDIR:-/tmp}/claude-statusline-input.json"

j() { jq -r "$1 // empty" <<<"$input" 2>/dev/null; }

GREEN=$'\e[38;5;114m'; BLUE=$'\e[38;5;111m'; YELLOW=$'\e[38;5;221m'
RED=$'\e[38;5;203m'; DIM=$'\e[38;5;245m'; BOLD=$'\e[1m'; R=$'\e[0m'
SEP=" ${DIM}│${R} "

model=$(j '.model.display_name')
effort=$(j '.effort.level // .effort')
ctx=$(j '.context_window.used_percentage')
five=$(j '.rate_limits.five_hour.used_percentage')
five_reset=$(j '.rate_limits.five_hour.resets_at')
week=$(j '.rate_limits.seven_day.used_percentage')
week_reset=$(j '.rate_limits.seven_day.resets_at')

# Rate limits are reported only for subscription plans.
if [ -n "$(j '.rate_limits')" ]; then plan="Subscription"; else plan="API"; fi

# Local reset time from epoch seconds (BSD date on macOS, GNU date elsewhere).
reset_at() {
  [ -n "$1" ] || return 0
  local t
  t=$(date -r "$1" +"$2" 2>/dev/null || date -d "@$1" +"$2" 2>/dev/null) || return 0
  printf ' %s↻ %s%s' "$DIM" "$t" "$R"
}

pct_color() {
  local p=${1%.*}
  if [ "${p:-0}" -ge 80 ]; then printf '%s' "$RED"
  elif [ "${p:-0}" -ge 50 ]; then printf '%s' "$YELLOW"
  else printf '%s' "$GREEN"; fi
}

bar() {
  local p=${1%.*} filled i out=""
  filled=$(( (${p:-0} + 5) / 10 ))
  [ "$filled" -gt 10 ] && filled=10
  for ((i = 0; i < 10; i++)); do
    if [ "$i" -lt "$filled" ]; then out+="▰"; else out+="▱"; fi
  done
  printf '%s' "$out"
}

line="${GREEN}◆${R} ${plan}"
[ -n "$model" ] && line+="${SEP}${BLUE}◆${R} ${BOLD}${model}${R}"
[ -n "$effort" ] && line+="${SEP}effort ${BLUE}${effort}${R}"
c=${ctx:-0}; c=${c%.*}
line+="${SEP}ctx $(pct_color "$c")$(bar "$c") ${c}%${R}"
if [ -n "$five" ]; then
  f=${five%.*}
  line+="${SEP}5h $(pct_color "$f")${f}%${R}$(reset_at "$five_reset" "%H:%M")"
fi
if [ -n "$week" ]; then
  w=${week%.*}
  line+="${SEP}7d $(pct_color "$w")${w}%${R}$(reset_at "$week_reset" "%a %H:%M")"
fi

printf '%s\n' "$line"

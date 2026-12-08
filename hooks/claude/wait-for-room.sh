#!/bin/bash
command=$(jq -r '.tool_input.command // empty')

if [ ! -r /proc/loadavg ]; then
  exit 0
fi

heavy='(^|[[:space:];&|(])(cargo[[:space:]]+(build|test|check|clippy|run|install|update)|(npm|pnpm|yarn|bun|vp)[[:space:]]([^;&|]*[[:space:]])?(install|i|ci|add|update|build|test|check|typecheck|check-types|lint|dev|e2e|preview)([[:space:]]|$)|npx[[:space:]]|bunx[[:space:]]|uvx[[:space:]]|tsc([[:space:]]|$)|vitest|playwright|lighthouse|turbo[[:space:]]|docker[[:space:]]+(build|compose)|make([[:space:]]|$))'
if ! [[ "$command" =~ $heavy ]]; then
  exit 0
fi

cores=$(nproc)
max_load=$((cores * 5 / 2))
min_available_gb=6
max_wait_seconds=570
waited=0

has_room() {
  local load available_gb
  load=$(cut -d' ' -f1 /proc/loadavg)
  load=${load%.*}
  available_gb=$(awk '/MemAvailable/ { print int($2 / 1048576) }' /proc/meminfo)
  [ "$load" -lt "$max_load" ] && [ "$available_gb" -ge "$min_available_gb" ]
}

while ! has_room && [ "$waited" -lt "$max_wait_seconds" ]; do
  sleep 15
  waited=$((waited + 15))
done

if [ "$waited" -gt 0 ]; then
  load=$(cut -d' ' -f1 /proc/loadavg)
  jq -n --arg context "The machine was busy, so this waited ${waited}s for room (load now ${load} on ${cores} cores). Other agents share it: run one heavy command at a time and cap its parallelism." \
    '{hookSpecificOutput: {hookEventName: "PreToolUse", additionalContext: $context}}'
fi
exit 0

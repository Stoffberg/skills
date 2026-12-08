#!/usr/bin/env bash
set -euo pipefail

usage="usage: sync.sh [--dry-run]"
dry_run=false
case "${1:-}" in
  --dry-run) dry_run=true ;;
  "") ;;
  -h | --help) echo "$usage"; exit 0 ;;
  *) echo "$usage" >&2; exit 64 ;;
esac

script_dir=$(dirname "${BASH_SOURCE[0]}")
REPO_ROOT=$(cd -P "$script_dir" && pwd -P)
repo_root_logical=$(cd "$script_dir" && pwd -L)
instructions="$REPO_ROOT/global/AGENTS.md"

created=0
updated=0
removed=0
skipped=0

act() {
  if $dry_run; then
    return 0
  fi
  "$@"
}

show() {
  local path=$1
  case "$path" in
    "$HOME"/*) path="~${path#"$HOME"}" ;;
  esac
  printf '%s' "$path"
}

ensure_dir() {
  local dir=$1
  if [ -d "$dir" ]; then
    return 0
  fi
  echo "+ $(show "$dir")/"
  act mkdir -p "$dir"
}

link() {
  local source=$1 target=$2
  if [ -L "$target" ]; then
    if [ "$(readlink "$target")" = "$source" ]; then
      return 0
    fi
    echo "~ $(show "$target") -> $(show "$source")"
    act rm "$target"
    act ln -s "$source" "$target"
    updated=$((updated + 1))
    return 0
  fi
  if [ -e "$target" ]; then
    echo "! $(show "$target") is not a symlink; left alone"
    skipped=$((skipped + 1))
    return 0
  fi
  echo "+ $(show "$target") -> $(show "$source")"
  act ln -s "$source" "$target"
  created=$((created + 1))
}

is_inside_repo() {
  case "$1" in
    "$REPO_ROOT" | "$REPO_ROOT"/* | "$repo_root_logical" | "$repo_root_logical"/*) return 0 ;;
  esac
  return 1
}

links_into_repo() {
  local path=$1 hops=0 target
  while [ -L "$path" ] && [ "$hops" -lt 40 ]; do
    target=$(readlink "$path")
    case "$target" in
      /*) ;;
      *) target="$(dirname "$path")/$target" ;;
    esac
    if is_inside_repo "$target"; then
      return 0
    fi
    path=$target
    hops=$((hops + 1))
  done
  return 1
}

skill_names=()
for skill_dir in "$REPO_ROOT"/skills/*/; do
  skill_names+=("$(basename "$skill_dir")")
done

skill_targets=()
claude_profiles=()
for profile in "$HOME"/.claude "$HOME"/.claude_*; do
  if [ -d "$profile" ] && [ ! -L "$profile" ]; then
    claude_profiles+=("$profile")
    skill_targets+=("$profile/skills")
  fi
done
if [ -d "$HOME/.gemini" ]; then
  skill_targets+=("$HOME/.gemini/config/skills")
fi
if [ -d "$HOME/.codex" ]; then
  skill_targets+=("$HOME/.codex/skills")
fi

stale_links=()
for skills_target in ${skill_targets[@]+"${skill_targets[@]}"}; do
  for entry in "$skills_target"/* "$skills_target"/.[!.]*; do
    if [ ! -L "$entry" ] || [ -d "$REPO_ROOT/skills/$(basename "$entry")" ]; then
      continue
    fi
    if links_into_repo "$entry"; then
      stale_links+=("$entry")
    fi
  done
done

for profile in ${claude_profiles[@]+"${claude_profiles[@]}"}; do
  link "$instructions" "$profile/CLAUDE.md"
done
if [ -d "$HOME/.gemini" ]; then
  link "$instructions" "$HOME/.gemini/AGENTS.md"
fi
if [ -d "$HOME/.codex" ]; then
  link "$instructions" "$HOME/.codex/AGENTS.md"
fi

for skills_target in ${skill_targets[@]+"${skill_targets[@]}"}; do
  ensure_dir "$skills_target"
  for name in "${skill_names[@]}"; do
    link "$REPO_ROOT/skills/$name" "$skills_target/$name"
  done
done

for stale in ${stale_links[@]+"${stale_links[@]}"}; do
  echo "- $(show "$stale")"
  act rm "$stale"
  removed=$((removed + 1))
done

if [ -d "$HOME/.gemini" ]; then
  for provider_config in "$HOME"/.t3/userdata/providers/antigravity/*/config; do
    if [ -d "$provider_config" ]; then
      link "$HOME/.gemini/config/skills" "$provider_config/skills"
    fi
  done
fi

mode=""
if $dry_run; then
  mode=" (dry run, nothing changed)"
fi
echo "sync: $created created, $updated updated, $removed removed, $skipped skipped$mode"

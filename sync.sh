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

REPO_ROOT=$(cd -P "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
instructions="$REPO_ROOT/global/AGENTS.md"
home_dir="${HOME%/}"
manifest="${XDG_STATE_HOME:-$home_dir/.local/state}/skills-sync/managed"

created=0 updated=0 removed=0 skipped=0
managed_targets=()

act() { $dry_run || ${1+"$@"}; }
in_manifest() { [ -f "$manifest" ] && grep -Fqx -- "$1" "$manifest"; }
files_match() { [ -f "$2" ] && [ ! -L "$2" ] && cmp -s "$1" "$2"; }
dirs_match() { [ -d "$2" ] && [ ! -L "$2" ] && [ -z "$(find "$2" -type l 2>/dev/null)" ] && diff -rq -x .DS_Store "$1" "$2" >/dev/null 2>&1; }
skip() { echo "! $(show "$1") $2; left alone"; skipped=$((skipped + 1)); }
ensure_dir() { [ -d "$1" ] && return 0; echo "+ $(show "$1")/"; act mkdir -p "$1"; }

show() {
  case "$1" in
    "$home_dir"/*) printf '~%s' "${1#"$home_dir"}" ;;
    *) printf '%s' "$1" ;;
  esac
}

in_list() {
  local needle=$1 item
  shift
  for item in ${1+"$@"}; do
    if [ "$item" = "$needle" ]; then return 0; fi
  done
  return 1
}

is_managed_symlink() {
  python3 -c '
import os, sys
def canon(p):
    p = os.path.normpath(p)
    return os.path.join(os.path.realpath(os.path.dirname(p)), os.path.basename(p))
repo, link = os.path.realpath(sys.argv[1]), sys.argv[2]
resolved = os.path.realpath(link)
if resolved == repo or resolved.startswith(repo + os.sep): sys.exit(0)
raw = os.readlink(link)
direct = canon(raw if os.path.isabs(raw) else os.path.join(os.path.dirname(link), raw))
sys.exit(0 if any(direct == canon(e) for e in sys.argv[3:]) else 1)
' "$REPO_ROOT" "$@"
}

copy_file() {
  if $dry_run; then return 0; fi
  local tmp
  tmp=$(mktemp "$(dirname "$2")/.skills-sync.XXXXXX")
  cp -p "$1" "$tmp" || { rm -f "$tmp"; return 1; }
  if [ -L "$2" ]; then rm "$2"; fi
  mv -f "$tmp" "$2" || { rm -f "$tmp"; return 1; }
}

copy_dir() {
  if $dry_run; then return 0; fi
  local stage
  stage=$(mktemp -d "$(dirname "$2")/.skills-sync.XXXXXX")
  cp -Rp "$1" "$stage/new" || { rm -rf "$stage"; return 1; }
  find "$stage/new" -name '.DS_Store' -delete
  if [ -L "$2" ]; then rm "$2"; elif [ -d "$2" ]; then mv "$2" "$stage/old"; fi
  if ! mv "$stage/new" "$2"; then
    if [ -d "$stage/old" ]; then mv "$stage/old" "$2"; fi
    rm -rf "$stage"
    return 1
  fi
  rm -rf "$stage"
}

entry_exists_as() {
  if [ "$1" = dir ]; then [ -d "$2" ]; else [ -f "$2" ]; fi
}

entry_matches() {
  if [ "$1" = dir ]; then dirs_match "$2" "$3"; else files_match "$2" "$3"; fi
}

copy_entry() {
  if [ "$1" = dir ]; then copy_dir "$2" "$3"; else copy_file "$2" "$3"; fi
}

sync_entry() {
  local kind=$1 source=$2 target=$3 legacy=${4:-}
  local label="regular file"
  if [ "$kind" = dir ]; then label="directory"; fi
  if [ -L "$target" ]; then
    if ! is_managed_symlink "$target" ${legacy:+"$legacy"}; then skip "$target" "is an unrelated symlink"; return 0; fi
  elif entry_exists_as "$kind" "$target"; then
    if entry_matches "$kind" "$source" "$target"; then managed_targets+=("$target"); return 0; fi
    if ! in_manifest "$target"; then skip "$target" "already exists and differs"; return 0; fi
  elif [ -e "$target" ]; then
    skip "$target" "is not a $label"; return 0
  else
    echo "+ $(show "$target")"
    copy_entry "$kind" "$source" "$target"
    created=$((created + 1))
    managed_targets+=("$target")
    return 0
  fi
  echo "~ $(show "$target")"
  copy_entry "$kind" "$source" "$target"
  updated=$((updated + 1))
  managed_targets+=("$target")
}

preview_fresh_skills_target() {
  local dir=$1 name
  for name in ${skill_names[@]+"${skill_names[@]}"}; do
    echo "+ $(show "$dir/$name")"
    created=$((created + 1))
  done
}

prepare_skills_target() {
  local dir=$1 legacy=${2:-}
  if [ -L "$dir" ]; then
    if ! is_managed_symlink "$dir" ${legacy:+"$legacy"}; then skip "$dir" "is an unrelated symlink"; return 0; fi
    echo "~ $(show "$dir")/"
    act rm "$dir"
    act mkdir -p "$dir"
    updated=$((updated + 1))
    if $dry_run; then preview_fresh_skills_target "$dir"; return 0; fi
  elif [ ! -d "$dir" ]; then
    if [ -e "$dir" ]; then skip "$dir" "is not a directory"; return 0; fi
    ensure_dir "$dir"
    if $dry_run; then preview_fresh_skills_target "$dir"; return 0; fi
  fi
  skill_targets+=("$dir")
}

is_removable_managed_skill() {
  local entry=$1 parent name
  if [ -z "$entry" ]; then return 1; fi
  if [ ! -d "$entry" ]; then return 1; fi
  if [ -L "$entry" ]; then return 1; fi
  parent=$(dirname "$entry")
  name=$(basename "$entry")
  if [ -z "$name" ]; then return 1; fi
  if [ "$name" = "." ]; then return 1; fi
  if [ "$name" = ".." ]; then return 1; fi
  if [ "$entry" != "$parent/$name" ]; then return 1; fi
  if [ -L "$parent" ]; then return 1; fi
  if [ -d "$REPO_ROOT/skills/$name" ]; then return 1; fi
  if ! in_list "$parent" ${skill_targets[@]+"${skill_targets[@]}"}; then return 1; fi
  return 0
}

write_manifest() {
  if $dry_run; then return 0; fi
  local dir tmp entry
  dir=$(dirname "$manifest")
  mkdir -p "$dir"
  tmp=$(mktemp "$dir/.managed.XXXXXX")
  for entry in ${managed_targets[@]+"${managed_targets[@]}"}; do
    printf '%s\n' "$entry"
  done | LC_ALL=C sort -u > "$tmp"
  mv -f "$tmp" "$manifest"
}

skill_names=()
for skill_dir in "$REPO_ROOT"/skills/*/; do
  if [ -d "$skill_dir" ]; then skill_names+=("$(basename "$skill_dir")"); fi
done

skill_targets=()
for profile in "$home_dir"/.claude "$home_dir"/.claude_*; do
  if [ -d "$profile" ] && [ ! -L "$profile" ]; then
    if [ "$profile" = "$home_dir/.claude" ]; then
      sync_entry file "$instructions" "$profile/CLAUDE.md"
    fi
    prepare_skills_target "$profile/skills"
  fi
done
if [ -d "$home_dir/.gemini" ] || [ -d "$home_dir/.t3/userdata/providers/antigravity" ]; then
  ensure_dir "$home_dir/.gemini"
  sync_entry file "$instructions" "$home_dir/.gemini/AGENTS.md"
  prepare_skills_target "$home_dir/.gemini/config/skills"
  for provider_dir in "$home_dir"/.t3/userdata/providers/antigravity/*; do
    if [ -d "$provider_dir/config" ]; then
      sync_entry file "$instructions" "$provider_dir/AGENTS.md" "$home_dir/.gemini/AGENTS.md"
      prepare_skills_target "$provider_dir/config/skills" "$home_dir/.gemini/config/skills"
    fi
  done
fi
if [ -d "$home_dir/.codex" ]; then
  sync_entry file "$instructions" "$home_dir/.codex/AGENTS.md"
  prepare_skills_target "$home_dir/.codex/skills"
fi

for skills_target in ${skill_targets[@]+"${skill_targets[@]}"}; do
  for name in ${skill_names[@]+"${skill_names[@]}"}; do
    sync_entry dir "$REPO_ROOT/skills/$name" "$skills_target/$name"
  done
  for entry in "$skills_target"/* "$skills_target"/.[!.]*; do
    if [ ! -L "$entry" ] || [ -d "$REPO_ROOT/skills/$(basename "$entry")" ]; then continue; fi
    if is_managed_symlink "$entry"; then
      echo "- $(show "$entry")"
      act rm "$entry"
      removed=$((removed + 1))
    fi
  done
done

if [ -f "$manifest" ]; then
  while IFS= read -r entry || [ -n "$entry" ]; do
    if ! is_removable_managed_skill "$entry"; then continue; fi
    echo "- $(show "$entry")"
    act rm -rf "$entry"
    removed=$((removed + 1))
  done < <(LC_ALL=C sort -u "$manifest")
fi

write_manifest

mode=""
if $dry_run; then mode=" (dry run, nothing changed)"; fi
echo "sync: $created created, $updated updated, $removed removed, $skipped skipped$mode"

#!/bin/bash
command=$(jq -r '.tool_input.command // empty')

delete_verb='(branch[^;&|]*[[:space:]](-d|-D|--delete)([[:space:]]|$)|tag[^;&|]*[[:space:]](-d|--delete)([[:space:]]|$)|push[^;&|]*[[:space:]](-d|--delete)([[:space:]]|$)|worktree[[:space:]]+remove|update-ref[[:space:]]+-d)'
bulk_input='(xargs|\$\(|`|(^|[;&|(][[:space:]]*)(for|while)[[:space:]]|--merged|--no-merged|--list|[[:space:]]-l[[:space:]])'

if [[ "$command" =~ git ]] && [[ "$command" =~ $delete_verb ]] && [[ "$command" =~ $bulk_input ]]; then
  echo "Refused: this deletes git branches, tags or worktrees by pattern or loop. Delete only what you made, by exact name, for example \`git branch -D fix/one fix/two\`. Other local branches may be unpushed work." >&2
  exit 2
fi
exit 0

#!/usr/bin/env bash
# Keeps the shared Claude Code skills the same in every Levuche repo.
#
# The canonical copy of each shared skill is in this repo (Levuche/design),
# under .claude/skills/<name>/, and .claude/skills/shared.txt lists them.
# Run it from anywhere, with the repos cloned side by side:
#
#   scripts/sync-skills.sh            copy design's shared skills into
#                                     ../app ../website ../ui ../kit
#   scripts/sync-skills.sh --check    list copies that differ, change nothing
#                                     (exits 1 when something differs)
#   scripts/sync-skills.sh --pull app copy app's shared skills into design,
#                                     after changing one there
#
# It only copies files. Commit the result in each repo on a docs/ branch and
# open a pull request (into dev, or main for design).
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
root="$(cd "$here/.." && pwd)"
skills="$here/.claude/skills"
repos=(app website ui kit)

mapfile -t shared < <(grep -Ev '^\s*(#|$)' "$skills/shared.txt")

copy_skill() { # from-dir to-dir name
  rm -rf "$2/$3"
  mkdir -p "$2"
  cp -R "$1/$3" "$2/$3"
}

case "${1:-}" in
  --check)
    status=0
    for repo in "${repos[@]}"; do
      target="$root/$repo/.claude/skills"
      [ -d "$root/$repo" ] || { echo "skip $repo: not cloned at $root/$repo"; continue; }
      for name in "${shared[@]}"; do
        if ! diff -qr "$skills/$name" "$target/$name" >/dev/null 2>&1; then
          echo "differs: $repo/.claude/skills/$name"
          status=1
        fi
      done
    done
    [ "$status" = 0 ] && echo "All shared skills match."
    exit "$status"
    ;;
  --pull)
    repo="${2:?name the repo to pull from, for example: --pull app}"
    source_dir="$root/$repo/.claude/skills"
    for name in "${shared[@]}"; do
      [ -d "$source_dir/$name" ] && copy_skill "$source_dir" "$skills" "$name"
    done
    echo "Copied the shared skills from $repo into design. Review with git diff."
    ;;
  "")
    for repo in "${repos[@]}"; do
      [ -d "$root/$repo" ] || { echo "skip $repo: not cloned at $root/$repo"; continue; }
      target="$root/$repo/.claude/skills"
      for name in "${shared[@]}"; do
        copy_skill "$skills" "$target" "$name"
      done
      cp "$skills/shared.txt" "$target/shared.txt"
      echo "synced $repo"
    done
    ;;
  *)
    sed -n '2,16p' "$0"
    exit 2
    ;;
esac

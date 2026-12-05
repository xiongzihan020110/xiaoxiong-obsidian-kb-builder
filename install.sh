#!/usr/bin/env sh
set -eu

SKILL_NAME="xiaoxiong-obsidian-kb-builder"
REPO_URL="https://github.com/xiongzihan020110/xiaoxiong-obsidian-kb-builder.git"

if [ -n "${SKILLS_DIR:-}" ]; then
  TARGET_ROOT="$SKILLS_DIR"
elif [ -d "$HOME/.workbuddy/skills" ]; then
  TARGET_ROOT="$HOME/.workbuddy/skills"
elif [ -d "$HOME/.claude/skills" ]; then
  TARGET_ROOT="$HOME/.claude/skills"
elif [ -d "./.claude/skills" ]; then
  TARGET_ROOT="./.claude/skills"
else
  echo "ERROR: cannot detect skills directory." >&2
  echo "Set SKILLS_DIR explicitly, e.g. SKILLS_DIR=/path/to/skills bash install.sh" >&2
  exit 1
fi

TARGET="$TARGET_ROOT/$SKILL_NAME"

if [ -e "$TARGET" ]; then
  if [ -f "$TARGET/SKILL.md" ]; then
    echo "ALREADY_INSTALLED: $TARGET"
    exit 0
  fi
  echo "ERROR: $TARGET exists but is not a valid skill directory." >&2
  exit 1
fi

mkdir -p "$TARGET_ROOT"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

git clone --depth 1 "$REPO_URL" "$TMP_DIR/$SKILL_NAME"
mv "$TMP_DIR/$SKILL_NAME" "$TARGET"

if [ -f "$TARGET/SKILL.md" ]; then
  echo "INSTALLED: $TARGET"
else
  echo "ERROR: installation finished but SKILL.md is missing." >&2
  exit 1
fi

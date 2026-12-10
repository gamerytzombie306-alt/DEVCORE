#!/usr/bin/env bash
# Publish DEVCORE to GitHub.
#
# Requires an authenticated `gh` CLI (gh auth login) with `repo` scope.
# Idempotent: if the repository exists, it verifies and pushes instead of
# recreating. Never force-pushes and never deletes anything remote.
set -euo pipefail

REPO_NAME="DEVCORE"
DESCRIPTION="A curated, extensible AI skills and engineering knowledge library for game development, software engineering, AI agents, 3D design, automation, business, marketing, security and creative production."
TOPICS="ai-agents,agent-skills,opencode,roblox,gamedev,blender,automation,security,claude-code"

cd "$(dirname "$0")/.."

echo "==> Pre-flight checks"
if ! command -v gh >/dev/null 2>&1; then
  echo "ERROR: gh is not installed." >&2
  exit 1
fi
if ! gh auth status >/dev/null 2>&1; then
  echo "ERROR: gh is not authenticated. Run: gh auth login" >&2
  exit 1
fi

python3 scripts/validate_skills.py
python3 scripts/check_links.py
python3 scripts/scan_secrets.py
python3 scripts/build_index.py --check
python3 scripts/build_catalog.py --check

echo "==> Preparing git repository"
if [ ! -d .git ]; then
  git init -q -b main
fi
git add -A
if ! git diff --cached --quiet; then
  git -c user.name="${GIT_AUTHOR_NAME:-DEVCORE}" \
      -c user.email="${GIT_AUTHOR_EMAIL:-devcore@users.noreply.github.com}" \
      commit -q -m "Publish DEVCORE v0.1.0"
  echo "    committed local changes"
fi

OWNER="$(gh api user --jq .login)"
echo "==> Authenticated as: $OWNER"

if gh repo view "$OWNER/$REPO_NAME" >/dev/null 2>&1; then
  echo "==> Repository exists; adding remote and pushing"
  git remote get-url origin >/dev/null 2>&1 || \
    git remote add origin "https://github.com/$OWNER/$REPO_NAME.git"
  git push -u origin main
else
  echo "==> Creating $OWNER/$REPO_NAME"
  gh repo create "$OWNER/$REPO_NAME" --public \
    --description "$DESCRIPTION" \
    --source . --remote origin --push
fi

echo "==> Configuring repository"
TOPIC_ARGS=()
IFS=',' read -ra TOPIC_LIST <<< "$TOPICS"
for t in "${TOPIC_LIST[@]}"; do
  TOPIC_ARGS+=(--add-topic "$t")
done
gh repo edit "$OWNER/$REPO_NAME" --description "$DESCRIPTION" "${TOPIC_ARGS[@]}" >/dev/null

if git rev-parse v0.1.0 >/dev/null 2>&1; then
  git push origin v0.1.0 || true
else
  git tag -a v0.1.0 -m "DEVCORE v0.1.0" || true
  git push origin v0.1.0 || true
fi

echo "==> Verifying"
URL="https://github.com/$OWNER/$REPO_NAME"
STATUS="$(curl -s -o /dev/null -w '%{http_code}' "$URL")"
VISIBILITY="$(gh repo view "$OWNER/$REPO_NAME" --json visibility --jq .visibility)"
FILES="$(gh api "repos/$OWNER/$REPO_NAME/git/trees/main?recursive=1" --jq '[.tree[] | select(.type=="blob")] | length')"
echo "    URL: $URL"
echo "    HTTP: $STATUS"
echo "    Visibility: $VISIBILITY"
echo "    Files on main: $FILES"
if [ "$STATUS" = "200" ]; then
  echo "PUBLISHED: $URL"
else
  echo "WARNING: repository page returned HTTP $STATUS" >&2
  exit 1
fi

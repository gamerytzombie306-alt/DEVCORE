# PUBLISH

The repository is complete and validated locally. Publication needs one thing this
environment does not have: an authenticated GitHub account.

## Why it stopped here

`gh auth status` reports no logged-in host, no `GH_TOKEN`/`GITHUB_TOKEN` is set,
and there is no stored credential. Creating a repository on your account without
your authorisation is not something this agent can or should do.

## One-time authentication

```bash
gh auth login
# choose: GitHub.com → HTTPS → login with a browser or paste a token
gh auth status   # must show a logged-in account
```

If you prefer a token:

```bash
gh auth login --with-token < /path/to/token.txt
```

The token needs `repo` scope (and `read:org` if the repository will live in an
organisation).

## Publish

```bash
cd DEVCORE
./scripts/publish.sh
```

The script:

1. Runs every validator and the self-tests; aborts on failure.
2. Creates the repository `DEVCORE` under the authenticated account if absent.
3. Pushes `main` with tags.
4. Sets the description, topics and homepage.
5. Prints the verified URL and visibility.

Manual equivalent:

```bash
gh repo create DEVCORE --public \
  --description "A curated, extensible AI skills and engineering knowledge library for game development, software engineering, AI agents, 3D design, automation, business, marketing, security and creative production." \
  --source . --remote origin --push
gh repo edit --add-topic ai-agents,agent-skills,opencode,roblox,gamedev,blender,automation,security
```

## Before making it public

```bash
python3 scripts/validate_skills.py
python3 scripts/check_links.py
python3 scripts/scan_secrets.py
python3 tests/test_devcore.py
```

All four must pass. Do not publish while any reports a failure.

## After publishing

1. Replace `<this-repository>` in `README.md` with the real clone URL.
2. Confirm the repository renders: README, SKILL_INDEX, SOURCE_CATALOG.
3. Confirm the default branch is `main` and the tree matches the local commit.
4. Tag the release: `git tag -a v0.1.0 -m "DEVCORE v0.1.0" && git push --tags`.
5. Update the status table in `README.md` from “requires an authenticated account”
   to `PUBLISHED`.

## Visibility choice

Default is **public** because the licence is MIT and the content is intended for
reuse. If you choose private, no functionality changes; installation instructions
still apply to clone access you grant.

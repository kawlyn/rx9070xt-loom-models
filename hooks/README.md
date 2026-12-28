# Git hooks

Version-controlled hooks for this repo. Currently: `commit-msg`, which tags
commits with the AI agent that produced them via a `Co-Authored-By:` trailer.

## Install (per clone)

```bash
git config core.hooksPath hooks
```

Uninstall: `git config --unset core.hooksPath`

Note: `core.hooksPath` replaces the default `.git/hooks` directory for this
repo — move any custom local hooks into `hooks/` if you have them.

## Usage

Prefix any commit with `AI_AGENT` to credit the tool that made it:

```bash
# bare name — email is derived as a slug: zed-local-qwen3@ai.local
AI_AGENT="Zed (local qwen3)" git commit -m "Tweak chart colors"

# explicit identity (recommended — use an email you control if you want
# GitHub to link the co-author to an account)
AI_AGENT="OpenCode <you@example.com>" git commit -m "Tweak chart colors"
```

Commits without `AI_AGENT` set are left untouched, so human commits and
agents that add their own trailers (e.g. Mistral Vibe) are unaffected.
The hook is idempotent: it won't duplicate an identity already credited in
the message, and it skips merge commits.

## Seeing attribution over time

```bash
git log --format='%h %s%n  %(trailers:key=Co-Authored-By,valueonly)'
```

Caveat: trailers are self-reported metadata — any tool can write any
identity. Treat them as informal history, not verified provenance.

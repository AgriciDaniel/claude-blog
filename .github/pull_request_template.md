## Summary
<!-- 1-3 bullet points describing what changed and why -->

## Type of change
- [ ] Bug fix (non-breaking change that fixes an issue)
- [ ] New feature (non-breaking change that adds functionality)
- [ ] Breaking change (fix or feature that changes existing behavior; explain below)
- [ ] Documentation update
- [ ] Security fix
- [ ] Refactor / chore (no functional change)

## Linked issue
<!-- e.g. Closes #123, Refs #456 -->

## Test plan
- [ ] Single-purpose PR, rebased cleanly on `main`
- [ ] Existing tests pass (`python3 -m pytest tests/ -v`) and new tests live under `tests/` (not `scripts/tests/`)
- [ ] Reused existing shared helpers (for example `skills/blog-google/scripts/google_auth.py` `execute_with_retries`) rather than adding duplicate plumbing
- [ ] `python3 .github/scripts/validate_plugin_tolerate_reserved_name.py --root .` passes
- [ ] Validators pass (`python3 scripts/lint_prose.py`, `python3 scripts/validate_skills.py --root .`, `python3 scripts/consistency_check.py --root .`, `python3 scripts/validate_public_release.py --root .`, `uv lock --check`)
- [ ] Manual testing completed for any user-facing flows
- [ ] No new U+2014, U+2013, or ` -- ` in prose; matches project style

## Documentation
- [ ] Docs updated (`README.md`, `CHANGELOG.md`, relevant `SKILL.md`, `docs/`)
- [ ] `docs/CONTRIBUTORS.md` updated if a third-party methodology was adapted
- [ ] No version-count drift (sub-skills count consistent across README, plugin.json, CLAUDE.md, docs/COMMANDS.md, blog/SKILL.md)

## Security checklist (if applicable)
- [ ] No new hardcoded secrets, API keys, or credentials
- [ ] No new `Bash` tool grants in agent frontmatter (`tests/test_security_guardrails.py` enforces)
- [ ] No unreviewed skill tool preapprovals (`allowed-tools` is supported metadata)
- [ ] Trust boundaries documented in SECURITY.md if new untrusted-data surfaces introduced

## Contributor reference
See [CONTRIBUTING.md](CONTRIBUTING.md) for development setup, code style, and PR guidelines.

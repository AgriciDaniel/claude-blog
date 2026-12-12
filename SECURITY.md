# Security Policy

## Reporting a vulnerability

Please report security issues privately. Do **not** open a public issue with technical details.

1. Open a private [GitHub Security Advisory](https://github.com/AgriciDaniel/claude-blog/security/advisories/new) on this repository. The "Report a vulnerability" button on the Security tab opens the same form.
2. If the advisory form is unavailable to you, open a public issue titled "Security contact request" with no technical detail. The maintainer will reply with a private channel.

Please include:

- A short description of the issue and the impact you believe it has.
- A minimal reproducer (file, command line, payload, or short script).
- The affected version and platform.
- A suggested fix, if you have one.

## Coordinated disclosure

claude-blog follows a **90-day coordinated disclosure** policy.

| Day | Event |
|---:|---|
| 0 | Maintainer acknowledges receipt. |
| ≤ 3 | Initial triage: severity (CVSS v3.1) and reproducibility confirmed. |
| ≤ 14 | Mitigation or fix candidate proposed. |
| ≤ 30 | Fix released in a patch version; reporter credited in the release notes (opt-out available). |
| ≤ 90 | Public advisory published, if not earlier. |

If a fix cannot ship within 90 days, the maintainer will ask for an extension with a clear technical reason. The reporter keeps the right to disclose at the 90-day mark.

## Supported versions

| Version line | Status |
|---|---|
| **2.4.x** | ✅ Supported: security and bug fixes. |
| < 2.4 | ❌ Unsupported. Please upgrade. |

## Scope

claude-blog is a set of Claude Code skills, agents and helper scripts that run on the user's own machine with the permissions the user grants Claude Code. Reports are especially welcome for:

- **Indirect prompt injection.** Web pages, search results, source documents and other content read during research are untrusted data. Content that makes the agent run tools, write files or leak local data beyond the user's request is in scope.
- **Unsafe fetching.** Helper scripts that fetch URLs being steered to local network or cloud metadata addresses.
- **Command and path handling.** Shell injection, path traversal or writes outside the intended output folders in the installers, scripts or skills.
- **Credential handling.** API keys or tokens read by the scripts being logged, written to output files or sent to unintended hosts.
- **Tampered installs.** Weaknesses in `install.sh`, `install.ps1` or the plugin install path that let altered files be delivered.

## Not covered

- Bugs that require an attacker who already controls the user's machine.
- Vulnerabilities in upstream dependencies. Please report those to their maintainers; dependency pins are kept in `requirements.txt` and `requirements.lock`.
- Quality of the generated content (SEO advice, wording, scores). Those are ordinary bugs.

## Practices

- No credentials or API keys are committed to this repository; `scripts/check_secrets.py` scans for them.
- Reports are triaged by the maintainer, and fixes are released with credit to the reporter unless they opt out.

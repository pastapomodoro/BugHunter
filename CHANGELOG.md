# Changelog

## v0.1.0 (2026-12-13)

Initial release.

- `bug-bounty-recon` skill (instructions in Italian) for authorized bug bounty recon, usable by any agent that runs shell commands and reads files.
- Five-step pipeline: subdomains, DNS resolution, live hosts, URLs and crawling, scanning. `httpx`, `katana` and `nuclei` are limited to 10 requests per second by default.
- Contact types (passive, DNS, active, aggressive, local), with user confirmation before the first active stage and before each aggressive one.
- `scope_filter.py`: keeps in-scope hosts and URLs. Supports exact hosts, `*.wildcard` subdomains, IPs and CIDR ranges. Exclusions always win, URLs containing a backslash are rejected, and an empty scope exits with an error.
- `diff_run.py`: prints lines that are new since the previous run, file by file. The first run is the baseline.
- Catalog of 100 tools and resources in 16 stages, with descriptions written for this project and updated commands for `httpx`, `nuclei`, `metabigor` and `trufflehog`.
- Install notes, including packages that share a name with a different tool.
- Guidance on triage, minimal proof, handling of sensitive data and report drafts.
- Standard-library tests for both scripts, run on Linux and macOS by GitHub Actions.
- Security policy, issue and pull request templates.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/logo-dark.svg">
    <img src=".github/assets/logo-light.svg" alt="BugHunter" width="420">
  </picture>
</p>

<p align="center"><strong>Stay in scope. Catch what changed.</strong></p>

<p align="center">
  <a href="https://github.com/pastapomodoro/BugHunter/actions/workflows/tests.yml"><img src="https://github.com/pastapomodoro/BugHunter/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-39FF88?labelColor=0A0B0D" alt="MIT license"></a>
  <a href="https://x.com/euxeney"><img src="https://img.shields.io/badge/follow-%40euxeney-39FF88?logo=x&labelColor=0A0B0D" alt="Follow @euxeney on X"></a>
</p>

<p align="center"><a href="https://bughunter-blond.vercel.app"><strong>Website</strong></a>: specs, commands and the searchable catalog of 100 tools</p>

<p align="center">
  <a href="https://github.com/pastapomodoro/BugHunter/releases/download/v0.1.0/bughunter-trailer.mp4"><img src=".github/assets/trailer.gif" alt="BugHunter trailer: the agent reads the program's rules, finds subdomains, drops what is off limits, asks before touching the target, and shows what is new on the next run" width="800"></a>
</p>

<p align="center"><a href="https://github.com/pastapomodoro/BugHunter/releases/download/v0.1.0/bughunter-trailer.mp4">Trailer with sound</a> (MP4, 30 s)</p>

BugHunter is an agent skill for **authorized** bug bounty recon. It reads a program's scope, runs the recon pipeline one step at a time, filters the lists it collects against that scope, and shows you what is new since the last run.

The skill's own instructions are written in Italian. The scripts and the tool descriptions are in English.

## Why BugHunter

- **Scope is enforced by a tested script, not by memory.** `scope_filter.py` keeps only the hosts you listed. Exclusions always win. An empty scope stops the run.
- **Every run is diffed against the last.** `diff_run.py` prints only the new lines: new subdomains, hosts back online, new findings.
- **100 tools and resources in 16 stages, with corrected commands.** Each entry says how it touches the target: passive, DNS, active, aggressive or local. Commands that were outdated or produced unusable output are fixed, and the fix is noted.

## Install

```bash
npx skills add pastapomodoro/BugHunter
```

Or copy the folder into your agent's skills directory. For Claude Code:

```bash
git clone https://github.com/pastapomodoro/BugHunter
mkdir -p ~/.claude/skills
cp -R BugHunter/skills/bug-bounty-recon ~/.claude/skills/
```

For other agents, use the skills folder named in their documentation.

The two scripts need only Python 3. The pipeline also needs the recon tools below. On macOS:

```bash
brew install subfinder httpx katana nuclei gau massdns go jq
go install github.com/d3mondev/puredns/v2@latest
go install github.com/tomnomnom/anew@latest
export PATH="$PATH:$(go env GOPATH)/bin"
```

On other systems, and for packages that share a name with a different tool, see [`references/install.md`](skills/bug-bounty-recon/references/install.md).

## Quick start

You need a program with a written policy. Read it before anything else: assets, exclusions, rate limits, required headers, and whether automated scanners are allowed. If they are not, stay with passive recon.

Create one folder per program, with two files.

`scope.txt`

```text
example.com          # this host only
*.example.com        # subdomains only, not example.com itself
192.0.2.0/24         # an IP or a CIDR range
```

`out.txt` (must exist, even if empty)

```text
status.example.com
*.corp.example.com
```

Then ask your agent:

> Use bug-bounty-recon on this program: <policy URL>. Scope is in scope.txt, exclusions in out.txt.

The skill tells the agent to show you a scope summary, then ask before the first active stage and again before each aggressive one.

### The pipeline

This is what the agent runs, from the program folder. You can run it by hand too. Replace `target.com`, and check the output of each step before starting the next.

```bash
export BBH="$HOME/.claude/skills/bug-bounty-recon"   # absolute path to the skill
FILTER() { python3 "$BBH/scripts/scope_filter.py" -s scope.txt -x out.txt; }

# 1. Subdomains (passive)
subfinder -d target.com -all -silent | FILTER | anew subs.txt

# 2. Resolution (DNS)
curl -sSfo resolvers.txt https://raw.githubusercontent.com/trickest/resolvers/main/resolvers.txt
puredns resolve subs.txt -r resolvers.txt -w resolved.txt

# 3. Live hosts (active): JSON for details, clean URLs for the next steps
httpx -l resolved.txt -sc -title -td -json -silent -rl 10 -o live.json
jq -r '.url' live.json | FILTER | sort -u > live.txt

# 4a. Archived URLs (passive)
gau --subs target.com | FILTER | anew urls.txt
# 4b. Crawl (active): -fs fqdn keeps it on the starting hosts
katana -list live.txt -jc -fs fqdn -silent -rl 10 | FILTER | anew urls.txt

# 5. Scan (aggressive)
nuclei -l live.txt -s medium,high,critical -etags dos,fuzz,intrusive -rl 10 -o findings.txt
```

`-rl 10` is a cautious default of 10 requests per second. The program's limit takes precedence. If the policy requires a header, add `-H 'Name: value'` to `httpx`, `katana` and `nuclei`.

A `nuclei` result is a hypothesis. Reproduce it by hand before you call it a bug.

### What the filter does not cover

- **Redirects.** It checks the hosts in a list, not where a request ends up.
- **Paths and ports.** A rule such as `example.com/admin` is rejected with an error. Handle those exclusions by hand.
- **Hostnames behind an excluded IP.** It does not resolve DNS, so an excluded CIDR matches IP addresses only.
- **Lists from before a scope change.** If the scope narrows, start with a new run folder or filter the old lists again.

Save both files as UTF-8 without a BOM, and write internationalized domains in punycode (`xn--...`).

## Monitoring

Keep each run in a dated folder:

```bash
TODAY="runs/$(date +%F)"; mkdir -p "$TODAY"

# Run the pipeline, writing every output file inside $TODAY. For example:
subfinder -d target.com -all -silent | FILTER | anew "$TODAY/subs.txt"
# ...and so on for resolved.txt, live.txt, urls.txt and findings.txt

PREV=$(ls -d runs/*/ 2>/dev/null | grep -v "$TODAY" | sort | tail -1)
python3 "$BBH/scripts/diff_run.py" --prev "$PREV" --curr "$TODAY"
```

Example output:

```text
== subs.txt (+1 new, 3 total) ==
staging.example.com

== live.txt (+1 new, 2 total) ==
https://staging.example.com

2 new since previous run
```

The first run has nothing to compare against, so it is the baseline and every line is printed. Lines that disappeared are not reported. A missing or empty output file is skipped, so check that each step finished.

Schedule it with cron or your agent's scheduler only where the policy allows recurring scans, and keep the same rate limit.

## Works with any agent

BugHunter needs an agent that can run shell commands and read files: Claude Code, Cursor, Cline and others. It is not tied to a model.

That includes local open models such as DeepSeek, Qwen or Llama, served by Ollama or LM Studio. With a local model and a local agent, your targets never leave your machine for a model provider: the scope, notes and tool output stay with you.

The recon tools still use the network. Passive sources and DNS resolvers see the names you query, and active stages contact the target.

## Rules of engagement

- **Authorized scope only.** Use BugHunter on programs whose written policy covers the asset, or on systems you have explicit permission to test. Public does not mean testable.
- **The policy wins.** Respect its rate limits, required headers, banned tests and rules on automated scanning.
- **Stop at minimal proof.** No other users' data, no persistence, no changes or deletions.
- **Do not log in with credentials you find.** Redact secrets and personal data in your notes.
- **You submit the report.** The agent drafts. You check it and decide.

You are responsible for how you use these tools.

## Tests

```bash
python3 -m unittest discover -s tests
```

Standard library only. The tests make no network requests.

## Author

Made by [@euxeney](https://x.com/euxeney). Feedback and new findings about the skill are welcome there or in the issues.

## License

[MIT](LICENSE)

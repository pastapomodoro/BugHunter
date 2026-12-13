# Catalogo: 100 strumenti in 16 fasi

Descrizioni in inglese; tipo di contatto e note sono aggiunti.

Tipi: passivo, DNS, attivo, aggressivo, locale (vedi SKILL.md); *risorsa* = dati o siti da consultare. Il tipo è quello dell'uso tipico: altre opzioni possono essere più invasive.


## 01 Scope & assets

Find out what the organisation owns, ASNs, IP ranges, certificates and acquisitions, before looking at subdomains.

1. **[bgp.he.net](https://bgp.he.net)** (passivo): Web lookup of autonomous systems: type a company name to see its ASNs, announced prefixes and peering.
2. **[asnmap](https://github.com/projectdiscovery/asnmap)** (passivo): CLI that turns an organisation name, domain or IP into ASN numbers and CIDR blocks.
   `asnmap -org 'Target Inc' -silent`
3. **[mapcidr](https://github.com/projectdiscovery/mapcidr)** (locale): Splits, merges and expands IP ranges into the shape the next tool expects.
   `mapcidr -cidr 192.0.2.0/24 -silent`
4. **[Metabigor](https://github.com/j3ssie/metabigor)** (passivo): Keyless OSINT for network ranges and ASN data, plus certificate and related-domain lookups. Sintassi aggiornata.
   `metabigor net AS13335`
5. **[tlsx](https://github.com/projectdiscovery/tlsx)** (attivo): Collects TLS certificates in bulk; the SAN and CN fields often name hosts and domains you had not seen.
   `tlsx -l hosts.txt -san -cn -silent`
6. **[cdncheck](https://github.com/projectdiscovery/cdncheck)** (locale): Labels IPs that belong to CDNs, clouds or WAFs, so you can skip infrastructure that is not the target's. Confronta gli IP con elenchi noti.
   `cdncheck -i ips.txt`
7. **[bounty-targets-data](https://github.com/arkadiyt/bounty-targets-data)** (passivo): Machine-readable scopes of public programs on the major platforms, refreshed many times a day.

## 02 Subdomains

Gather every name from passive sources, certificate logs and permutations. Sort out which ones are real afterwards.

8. **[subfinder](https://github.com/projectdiscovery/subfinder)** (passivo): Queries dozens of passive sources for subdomains in one run; the usual starting point.
   `subfinder -d target.com -all -silent -o subs.txt`
9. **[Amass](https://github.com/owasp-amass/amass)** (DNS): OWASP's asset-discovery engine, combining passive data, DNS work and a graph of what it finds. La versione 5 ha cambiato i comandi: controlla `-h`.
   `amass enum -d target.com`
10. **[assetfinder](https://github.com/tomnomnom/assetfinder)** (passivo): Minimal Go tool that lists domains and subdomains linked to a name. Fermo dal 2020.
   `assetfinder --subs-only target.com`
11. **[Findomain](https://github.com/Findomain/Findomain)** (passivo): Subdomain enumerator in Rust that reads certificate logs and APIs and can resolve what it finds.
   `findomain -t target.com -u subs.txt`
12. **[Chaos](https://chaos.projectdiscovery.io)** (passivo): ProjectDiscovery's dataset of subdomains for public bounty programs, queried with a small CLI.
   `chaos -d target.com -silent`
13. **[crt.sh](https://crt.sh)** (passivo): Searches Certificate Transparency logs: every certificate issued for a domain and the names it covers.
   `curl -s 'https://crt.sh/?q=%25.target.com&output=json' | jq -r '.[].name_value' | sort -u`
14. **[github-subdomains](https://github.com/gwen001/github-subdomains)** (passivo): Mines public GitHub code for subdomains of the target.
   `github-subdomains -d target.com -t $GITHUB_TOKEN`
15. **[alterx](https://github.com/projectdiscovery/alterx)** (DNS): Builds likely variations of known subdomains (dev-, -staging, api-) to test for resolution. Genera in locale; `dnsx` fa le query DNS.
   `cat subs.txt | alterx | dnsx -silent`

## 03 DNS resolve & brute

Keep only names that resolve, and brute-force the ones that were never published.

16. **[puredns](https://github.com/d3mondev/puredns)** (DNS): Bulk resolver and brute-forcer on top of massdns that drops wildcard and poisoned answers.
   `puredns resolve subs.txt -r resolvers.txt -w resolved.txt`
17. **[dnsx](https://github.com/projectdiscovery/dnsx)** (DNS): DNS multitool: resolve lists, fetch record types, detect wildcards, brute-force names.
   `dnsx -l subs.txt -a -resp -silent`
18. **[shuffledns](https://github.com/projectdiscovery/shuffledns)** (aggressivo): Wraps massdns for bulk resolution and active brute-force, with wildcard filtering.
   `shuffledns -d target.com -w words.txt -r resolvers.txt -mode bruteforce`
19. **[massdns](https://github.com/blechschmidt/massdns)** (DNS): Very fast stub resolver used as the engine behind puredns and shuffledns.
   `massdns -r resolvers.txt -t A -o S -w out.txt subs.txt`
20. **[trickest/resolvers](https://github.com/trickest/resolvers)** (risorsa): Frequently updated list of public resolvers that answer correctly, ready to feed to massdns.
   `wget https://raw.githubusercontent.com/trickest/resolvers/main/resolvers.txt`
21. **[dnsvalidator](https://github.com/vortexau/dnsvalidator)** (risorsa): Tests candidate resolvers against known-good answers so you keep only trustworthy ones.
   `dnsvalidator -tL https://public-dns.info/nameservers.txt -threads 100 -o resolvers.txt`

## 04 HTTP probing

See which hosts respond, what they run and what they look like. Screenshots are faster than reading thousands of status codes.

22. **[httpx](https://github.com/projectdiscovery/httpx)** (attivo): Checks which hosts serve HTTP and reports status, title and detected technologies in one pass. Corretto: JSON, così gli URL restano puliti.
   `httpx -l resolved.txt -sc -title -td -json -silent -rl 10 -o live.json`
23. **[gowitness](https://github.com/sensepost/gowitness)** (attivo): Takes headless-Chrome screenshots of live sites and builds a report you can browse.
   `gowitness scan file -f live.txt`
24. **[EyeWitness](https://github.com/RedSiege/EyeWitness)** (attivo): Screenshots sites, records headers and points out apps that may still use default credentials. Il percorso dello script dipende dalla versione: vedi README.
   `./EyeWitness.py -f live.txt --web`
25. **[wafw00f](https://github.com/EnableSecurity/wafw00f)** (attivo): Tells you which WAF, if any, is filtering requests to a URL.
   `wafw00f https://target.com`

## 05 Port scanning

Port 443 is the front door. Admin panels often sit on other ports.

26. **[naabu](https://github.com/projectdiscovery/naabu)** (aggressivo): Quick SYN/CONNECT port scanner whose output pipes straight into httpx or nuclei.
   `naabu -list hosts.txt -top-ports 1000 -silent`
27. **[Nmap](https://nmap.org)** (aggressivo): The standard port scanner, with service and version detection and the NSE script library. `-p- -T4` è rumoroso: riduci porte e velocità secondo la policy.
   `nmap -sV -sC -p- -T4 target.com`
28. **[masscan](https://github.com/robertdavidgraham/masscan)** (aggressivo): Asynchronous scanner designed for very large ranges; set a modest --rate on bounty targets.
   `masscan -p1-65535 192.0.2.0/24 --rate 1000`
29. **[RustScan](https://github.com/RustScan/RustScan)** (aggressivo): Finds open ports quickly, then hands them to Nmap for detailed probing.
   `rustscan -a target.com -- -sV`
30. **[smap](https://github.com/s0md3v/smap)** (passivo): Returns Nmap-style results from Shodan's free InternetDB without sending packets to the target.
   `smap -iL hosts.txt`

## 06 Crawling & URLs

Crawl what is live and pull what the archives remember. Old endpoints that still answer are good places to look.

31. **[katana](https://github.com/projectdiscovery/katana)** (attivo): Modern crawler with a headless mode that also pulls endpoints out of JavaScript.
   `katana -list live.txt -d 3 -jc -silent -o crawl.txt`
32. **[gau](https://github.com/lc/gau)** (passivo): Pulls historical URLs for a domain out of public archives (Wayback, Common Crawl, AlienVault OTX, URLScan).
   `gau --subs target.com > urls.txt`
33. **[waybackurls](https://github.com/tomnomnom/waybackurls)** (passivo): Lists every URL the Wayback Machine holds for a domain. Fermo dal 2022.
   `echo target.com | waybackurls`
34. **[waymore](https://github.com/xnl-h4ck3r/waymore)** (passivo): Archive URL collector with more sources than waybackurls, and it can save the archived responses.
   `waymore -i target.com -mode U`
35. **[hakrawler](https://github.com/hakluke/hakrawler)** (attivo): Small, quick crawler for URLs and JavaScript file paths.
   `echo https://target.com | hakrawler -subs`
36. **[GoSpider](https://github.com/jaeles-project/gospider)** (attivo): Fast spider that also reads sitemaps, robots.txt and JavaScript files.
   `gospider -s https://target.com -d 2 -c 10`
37. **[urlfinder](https://github.com/projectdiscovery/urlfinder)** (passivo): ProjectDiscovery's passive collector of URLs from many sources.
   `urlfinder -d target.com`
38. **[uro](https://github.com/s0md3v/uro)** (locale): Trims URL lists: removes duplicates, near-duplicates and uninteresting static files.
   `cat urls.txt | uro > clean.txt`
39. **[unfurl](https://github.com/tomnomnom/unfurl)** (locale): Extracts pieces of URLs, such as domains, paths, parameter names and values.
   `cat urls.txt | unfurl --unique keys`
40. **[gf](https://github.com/tomnomnom/gf)** (locale): grep with saved patterns that flag parameters likely to matter for XSS, SSRF or open redirects. Fermo dal 2020.
   `cat urls.txt | gf redirect`

## 07 JS & secrets

JavaScript exposes routes, keys and internal hostnames. Parse it with tools rather than by eye.

41. **[LinkFinder](https://github.com/GerbenJavado/LinkFinder)** (attivo): Extracts endpoints and their parameters from JavaScript files.
   `python3 linkfinder.py -i https://target.com/app.js -o cli`
42. **[SecretFinder](https://github.com/m4ll0k/SecretFinder)** (attivo): Built on LinkFinder; scans JavaScript for credentials such as API keys and access tokens.
   `python3 SecretFinder.py -i https://target.com/app.js -o cli`
43. **[jsluice](https://github.com/BishopFox/jsluice)** (locale): Bishop Fox's syntax-tree parser that pulls URLs, paths and secrets from JavaScript reliably.
   `jsluice urls app.js`
44. **[xnLinkFinder](https://github.com/xnl-h4ck3r/xnLinkFinder)** (attivo): Mines JavaScript, HTML pages and Burp project exports for endpoints and parameter names, then turns them into a custom wordlist.
   `xnLinkFinder -i https://target.com -sf target.com -o links.txt`
45. **[subjs](https://github.com/lc/subjs)** (attivo): Collects the JavaScript file URLs served by a list of live hosts.
   `cat live.txt | subjs`
46. **[sourcemapper](https://github.com/denandz/sourcemapper)** (attivo): Recovers original source files from publicly exposed JavaScript source maps.
   `sourcemapper -url https://target.com/main.js.map -output ./src`

## 08 Parameters

Undocumented parameters are attack surface. Find them before you fuzz them.

47. **[Arjun](https://github.com/s0md3v/Arjun)** (aggressivo): Guesses hidden query and body parameters, batching thousands of candidate names into a handful of requests.
   `arjun -u https://target.com/endpoint`
48. **[ParamSpider](https://github.com/devanshbatham/ParamSpider)** (passivo): Pulls parameterised URLs for a domain out of web archives.
   `paramspider -d target.com`
49. **[x8](https://github.com/Sh1Yo/x8)** (aggressivo): Hidden-parameter finder in Rust, accurate even on noisy responses.
   `x8 -u 'https://target.com/' -w params.txt`
50. **[Param Miner](https://github.com/PortSwigger/param-miner)** (aggressivo): Burp extension from PortSwigger that brute-forces hidden inputs, including headers, a staple of web cache poisoning work.

## 09 Content & fuzzing

Directories, files and API routes: a fast fuzzer and a good wordlist.

51. **[ffuf](https://github.com/ffuf/ffuf)** (aggressivo): Fast fuzzer for paths, virtual hosts, parameters, or any part of a request marked FUZZ.
   `ffuf -u https://target.com/FUZZ -w words.txt -ac -mc all -fc 404`
52. **[feroxbuster](https://github.com/epi052/feroxbuster)** (aggressivo): Content discovery in Rust that descends into each directory it finds.
   `feroxbuster -u https://target.com -w words.txt`
53. **[dirsearch](https://github.com/maurosoria/dirsearch)** (aggressivo): Veteran directory scanner in Python; ships a good default list and appends file extensions for you.
   `dirsearch -u https://target.com -e php,bak,zip`
54. **[gobuster](https://github.com/OJ/gobuster)** (aggressivo): Brute-forces directories, DNS names, virtual hosts and cloud buckets.
   `gobuster dir -u https://target.com -w words.txt`
55. **[Kiterunner](https://github.com/assetnote/kiterunner)** (aggressivo): Assetnote's API discovery tool: it sends realistic API requests rather than bare paths. Fermo dal 2021.
   `kr scan https://target.com -w routes-large.kite`
56. **[Burp Suite](https://portswigger.net/burp)** (attivo): Industry-standard proxy for inspecting and replaying traffic, extended by the BApp Store.
57. **[Caido](https://caido.io)** (attivo): Lightweight modern web security proxy built in Rust.
58. **[ZAP](https://github.com/zaproxy/zaproxy)** (aggressivo): Free proxy with a built-in active scanner, now maintained by the ZAP team after years under OWASP.

## 10 Vuln scanning

Templates and focused scanners for common issues: takeovers, misconfigurations, XSS, CORS, SQL injection.

59. **[nuclei](https://github.com/projectdiscovery/nuclei)** (aggressivo): Template-driven scanner with thousands of community checks for CVEs, misconfigurations and exposures. Aggiunti limite di velocità ed esclusioni.
   `nuclei -l live.txt -s medium,high,critical -etags dos,fuzz,intrusive -rl 10`
60. **[nuclei-templates](https://github.com/projectdiscovery/nuclei-templates)** (risorsa): The community library of checks that nuclei runs; reading it teaches what to look for.
   `nuclei -update-templates`
61. **[Dalfox](https://github.com/hahwul/dalfox)** (aggressivo): XSS scanner with parameter analysis, DOM checks and blind-XSS support.
   `dalfox file urls.txt`
62. **[sqlmap](https://github.com/sqlmapproject/sqlmap)** (aggressivo): Automates detection and exploitation of SQL injection; check the program rules first.
   `sqlmap -u 'https://target.com/item?id=1' --batch`
63. **[subzy](https://github.com/PentestPad/subzy)** (attivo): Tests a list of subdomains for known takeover fingerprints.
   `subzy run --targets subs.txt`
64. **[can-i-take-over-xyz](https://github.com/EdOverflow/can-i-take-over-xyz)** (risorsa): Reference of which third-party services allow subdomain takeover, and under what conditions. Non rivendicare un sottodominio se la policy non lo permette.
65. **[interactsh](https://github.com/projectdiscovery/interactsh)** (attivo): Out-of-band server that records callbacks from blind SSRF, XXE and RCE tests.
   `interactsh-client`

## 11 Cloud & buckets

Storage buckets and cloud resources named after the target that are open or misconfigured.

66. **[cloud_enum](https://github.com/initstring/cloud_enum)** (attivo): Looks for public AWS, Azure and GCP resources named after a keyword.
   `python3 cloud_enum.py -k target`
67. **[S3Scanner](https://github.com/sa7mon/S3Scanner)** (attivo): Checks S3-compatible buckets for open access and lists what can be read. Non scaricare il contenuto dei bucket oltre la prova minima.
   `s3scanner -bucket target-assets`
68. **[GrayHatWarfare](https://buckets.grayhatwarfare.com)** (passivo): Search engine for publicly open cloud buckets and their files.

## 12 GitHub & code leaks

Staff sometimes push keys and internal hostnames to public repositories. Search for them, then verify.

69. **[TruffleHog](https://github.com/trufflesecurity/trufflehog)** (passivo): Finds and classifies leaked credentials in git history, GitHub organisations, S3 and more, and can verify them. Flag aggiornato. La verifica prova la credenziale sul servizio.
   `trufflehog github --org=target --results=verified`
70. **[Gitleaks](https://github.com/gitleaks/gitleaks)** (locale): Fast secret scanner for git repositories, folders and standard input.
   `gitleaks git -v ./repo`
71. **[GitHub code search](https://github.com/search?type=code)** (passivo): Full-text search over public code. Combine the target domain with terms such as password, secret or internal.
   `"target.com" password`
72. **[git-hound](https://github.com/tillson/git-hound)** (passivo): Hunts GitHub for exposed API keys that match a domain or pattern.

## 13 Search engines

Internet-wide scan data: find hosts, certificates and exposed services without scanning yourself.

73. **[Shodan](https://www.shodan.io)** (passivo): Search engine for internet-facing devices and the services they expose.
   `ssl.cert.subject.cn:"target.com"`
74. **[Censys](https://censys.com)** (passivo): Internet-wide scan data covering hosts and certificates.
75. **[FOFA](https://en.fofa.info)** (passivo): Internet mapping engine with particularly good coverage of Asian networks.
76. **[ZoomEye](https://www.zoomeye.ai)** (passivo): Chinese-run internet scanner whose index covers devices, open services and web frameworks.
77. **[Netlas](https://netlas.io)** (passivo): Searchable internet scan data: hosts, DNS, WHOIS and certificates.
78. **[LeakIX](https://leakix.net)** (passivo): Indexes exposed services and the data leaks found on them.
79. **[urlscan.io](https://urlscan.io)** (attivo): Records how pages load, including requests, domains and scripts, and keeps an archive. La ricerca è passiva; una nuova scansione visita il target e può essere pubblica.
80. **[uncover](https://github.com/projectdiscovery/uncover)** (passivo): One CLI to query Shodan, Censys, FOFA and others with your own API keys.
   `uncover -q 'ssl:"target.com"' -e shodan,censys`

## 14 Automation

Frameworks that chain the whole workflow, and the small tools that hold it together.

81. **[reconFTW](https://github.com/six2dez/reconftw)** (aggressivo): Single script that runs the full recon chain: subdomains, probing, URLs, JavaScript and vulnerability checks.
   `./reconftw.sh -d target.com -r`
82. **[BBOT](https://github.com/blacklanternsecurity/bbot)** (aggressivo): Black Lantern Security's recursive recon and OSINT engine, driven by presets.
   `bbot -t target.com -p subdomain-enum`
83. **[Osmedeus](https://github.com/j3ssie/osmedeus)** (aggressivo): Runs recon and scanning workflows defined as reusable pipelines, across many targets.
84. **[Axiom](https://github.com/pry0cc/axiom)** (aggressivo): Creates a fleet of cloud instances and spreads scan jobs across them.
   `axiom-scan subs.txt -m httpx -o live.txt`
85. **[anew](https://github.com/tomnomnom/anew)** (locale): Adds only lines that are not already in a file, which makes run-to-run diffs easy.
   `subfinder -d target.com -silent | anew subs.txt`
86. **[notify](https://github.com/projectdiscovery/notify)** (locale): Forwards lines from any command to chat services such as Slack, Discord or Telegram. Invia i risultati a un servizio esterno: chiedi prima.
   `nuclei -l live.txt -silent | notify`
87. **[pdtm](https://github.com/projectdiscovery/pdtm)** (locale): Installs and updates the whole ProjectDiscovery tool set with one command.
   `pdtm -ia`

## 15 Wordlists & payloads

A fuzzer is only as good as the list it is fed.

88. **[SecLists](https://github.com/danielmiessler/SecLists)** (risorsa): The standard collection of lists: paths, DNS names, parameters and fuzzing payloads.
89. **[Assetnote Wordlists](https://wordlists.assetnote.io)** (risorsa): Regularly regenerated wordlists built from real internet data, including API routes.
90. **[OneListForAll](https://github.com/six2dez/OneListForAll)** (risorsa): A single merged and deduplicated wordlist for web fuzzing.
91. **[n0kovo_subdomains](https://github.com/n0kovo/n0kovo_subdomains)** (risorsa): Subdomain wordlist derived from TLS certificates collected across the IPv4 space.
92. **[PayloadsAllTheThings](https://github.com/swisskyrepo/PayloadsAllTheThings)** (risorsa): Payloads and filter-evasion techniques for each major web vulnerability class.

## 16 Programs & learning

Where to find programs with a written scope, and where to learn from real reports.

93. **[HackerOne](https://hackerone.com/bug-bounty-programs)** (risorsa): The largest bug bounty platform; its Hacktivity feed publishes disclosed reports.
94. **[Bugcrowd](https://bugcrowd.com/engagements)** (risorsa): Platform for crowdsourced programs and vulnerability disclosure policies, with clear scope pages.
95. **[Intigriti](https://www.intigriti.com/researchers/bug-bounty-programs)** (risorsa): Bug bounty platform based in Europe, with open programs and a monthly hacking challenge.
96. **[YesWeHack](https://yeswehack.com/programs)** (risorsa): French platform with open programs plus Dojo, a free practice environment.
97. **[PortSwigger Web Security Academy](https://portswigger.net/web-security)** (risorsa): Free hands-on labs for every web vulnerability class, from the makers of Burp.
98. **[Pentester Land writeups](https://pentester.land/writeups/)** (risorsa): Searchable index of public bug bounty writeups, by vulnerability type and program.
99. **[Resources for beginner hunters](https://github.com/nahamsec/Resources-for-Beginner-Bug-Bounty-Hunters)** (risorsa): NahamSec's curated starting path of courses, tools and talks.
100. **[HowToHunt](https://github.com/KathanP19/HowToHunt)** (risorsa): Step-by-step methodology notes for each vulnerability class.

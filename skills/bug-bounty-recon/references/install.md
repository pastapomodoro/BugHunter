# Installazione

Installa solo ciò che serve alla fase, dopo l'ok dell'utente. Controlla prima con `command -v <nome>`. I comandi `brew` sono verificati su macOS (Homebrew, 13 dicembre 2026); su Linux quasi tutti gli strumenti Go si installano con `go install`, quelli Python con `pipx`, e il resto dipende dalla distribuzione. Gli script della skill (`scope_filter.py`, `diff_run.py`) richiedono solo Python 3 e girano ovunque.

## Minimo per la pipeline

```bash
brew install subfinder httpx katana nuclei gau massdns go
go install github.com/d3mondev/puredns/v2@latest
go install github.com/tomnomnom/anew@latest
export PATH="$PATH:$(go env GOPATH)/bin"
```

`puredns` richiede `massdns`. `jq` serve per leggere `live.json`.

## Disponibili con `brew install`

asnmap, mapcidr, tlsx, cdncheck, subfinder, amass, findomain, chaos-client, dnsx, shuffledns, massdns, httpx, naabu, nmap, masscan, rustscan, smap, katana, gau, arjun, ffuf, feroxbuster, gobuster, nuclei, dalfox, sqlmap, s3scanner, trufflehog, gitleaks, uncover, notify, pdtm

## Omonimi: NON installare con brew

- `gf`: su brew è il framework GoFrame. Quello giusto è `go install github.com/tomnomnom/gf@latest`; i pattern vanno aggiunti a parte.
- `urlfinder`: su brew è pingc0y/URLFinder. Quello giusto è projectdiscovery/urlfinder, installabile con `pdtm`.
- `httpx`: su brew è quello giusto, ma la libreria Python `httpx` può installare un comando con lo stesso nome. Se `httpx -version` non mostra ProjectDiscovery, controlla `which -a httpx`.

## Non trovati su brew

assetfinder, alterx, puredns, gowitness, wafw00f, waybackurls, hakrawler, gospider, uro, unfurl, jsluice, dirsearch, interactsh, anew, seclists.
Segui il README del repository indicato in `tools.md`. Per gli strumenti Python usa `pipx`, non `pip` globale.

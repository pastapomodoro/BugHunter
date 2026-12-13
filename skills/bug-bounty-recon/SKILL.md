---
name: bug-bounty-recon
description: Recon per bug bounty autorizzati - legge lo scope di un programma, sceglie tra 100 strumenti in 16 fasi (subfinder, httpx, katana, nuclei, ffuf...), esegue la pipeline scope → sottodomini → DNS → host vivi → URL/JS → scansione e segue nel tempo cosa cambia, con controlli di scope e rate limit. Usala quando l'utente parla di bug bounty, recon, sottodomini, scope HackerOne/Bugcrowd/Intigriti/YesWeHack, monitoraggio di una superficie d'attacco, chiede quale strumento usare per una fase di recon, o vuole analizzare output di questi strumenti.
---

# Bug bounty recon

Funziona con qualsiasi agente che sa eseguire comandi di shell e leggere file (Claude Code, Cursor, Cline, agenti locali su Ollama/LM Studio...). Non dipende da un modello o da una piattaforma: gli strumenti girano nel terminale, la skill decide l'ordine e tiene lo scope.

Imposta all'inizio la variabile con la cartella di questa skill (dov'è questo `SKILL.md`), così gli script si trovano con qualsiasi agente e sistema operativo:

```bash
export BBH="$(cd "$(dirname SKILL.md)" && pwd)"   # oppure il percorso assoluto della skill
```

- `references/tools.md`: i 100 strumenti per fase, con tipo di contatto, comando e link. Leggi solo la fase che serve (`grep -n '^## '`).
- `references/install.md`: installazione degli strumenti e omonimi da evitare. Leggilo prima di installare.
- `scripts/scope_filter.py`: tiene solo gli host/URL in scope.
- `scripts/diff_run.py`: confronta un'esecuzione con la precedente e mostra solo le novità.

Se l'utente chiede solo un consiglio su uno strumento, rispondi dal catalogo senza avviare la pipeline.

## Prima di toccare un target

1. Serve un programma preciso con policy scritta. Se manca, chiedi il link. Essere "pubblico" non rende un sito testabile.
2. Leggi la policy aggiornata, non solo `bounty-targets-data`. Annota: asset in scope, esclusioni, scanner automatici ammessi o no, rate limit, header o User-Agent richiesti, test vietati.
3. Crea una cartella per programma con:
   - `scope.txt`: uno per riga. `example.com` vale solo per quell'host, `*.example.com` solo per i sottodomini, oppure IP/CIDR.
   - `out.txt`: esclusioni, stesso formato. Vincono sempre. Deve esistere anche se vuoto.
   - `notes.md`: URL della policy, data di lettura, limiti, comandi eseguiti.
4. Mostra all'utente il riepilogo dello scope. Chiedi conferma prima della prima fase attiva e di nuovo prima di quelle aggressive.

Se la policy vieta gli scanner automatici, fermati al recon passivo e all'analisi.

## Tipo di contatto

| Tipo | Significato | Conferma |
|---|---|---|
| passivo | interroga terze parti, non il target | no, ma lo scope serve |
| DNS | query DNS sui nomi del target | sì, una volta |
| attivo | richieste normali al target | sì, una volta |
| aggressivo | port scan, brute force, fuzzing, payload | sì, per ogni fase |
| locale | elabora file | no |

## Pipeline

Esegui dalla cartella del programma, un passo alla volta, guardando l'output prima del successivo. `target.com` è un segnaposto. `FILTER` va ridefinita in ogni nuova shell.

```bash
FILTER() { python3 "$BBH/scripts/scope_filter.py" -s scope.txt -x out.txt; }

# 1. Sottodomini (passivo)
subfinder -d target.com -all -silent | FILTER | anew subs.txt

# 2. Risoluzione (DNS)
curl -sSfo resolvers.txt https://raw.githubusercontent.com/trickest/resolvers/main/resolvers.txt
puredns resolve subs.txt -r resolvers.txt -w resolved.txt

# 3. Host vivi (attivo): JSON per i dettagli, URL puliti per i passi dopo
httpx -l resolved.txt -sc -title -td -json -silent -rl 10 -o live.json
jq -r '.url' live.json | FILTER | sort -u > live.txt

# 4a. URL archiviati (passivo)
gau --subs target.com | FILTER | anew urls.txt
# 4b. Crawl (attivo): -fs fqdn lo tiene sugli host di partenza
katana -list live.txt -jc -fs fqdn -silent -rl 10 | FILTER | anew urls.txt

# 5. Scansione (aggressivo)
nuclei -l live.txt -s medium,high,critical -etags dos,fuzz,intrusive -rl 10 -o findings.txt
```

`-rl 10` è un valore prudente: il limite della policy prevale. Se è richiesto un header, aggiungi `-H 'Nome: valore'` a `httpx`, `katana` e `nuclei`.

Per la mappa di ASN e IP (`asnmap`) parti solo se la policy include l'infrastruttura: un IP dell'azienda non è per forza in scope, e può essere condiviso con altri clienti (controlla con `cdncheck`).

## Errori da evitare

- **`live.txt` sporco.** Una pipeline comune usa `httpx -sc -title -td -o live.txt`: scrive `https://x [200] [Titolo]`, che non è una lista di URL valida per `katana` e `nuclei`. Usa il passo 3 qui sopra.
- **Scope perso per strada.** Crawler, archivi e certificati restituiscono host esterni. Rifiltra ogni lista prima di una fase attiva. Il filtro controlla gli host di partenza, non i redirect né i percorsi: le esclusioni tipo `example.com/admin` vanno gestite a mano.
- **`trufflehog`**: usa `--results=verified` al posto di `--only-verified`. La verifica prova davvero la credenziale sul servizio: usa `--no-verification` se la policy non lo consente.
- **`metabigor`**: la sintassi attuale è `metabigor net AS13335`; quella vecchia (`net --org`) non funziona più.
- **Framework** (`reconFTW`, `BBOT`, `Osmedeus`): concatenano fasi attive in un comando. Leggi i moduli attivati prima di lanciarli.
- **`interactsh`**: i server pubblici vedono i callback. Non farci passare dati sensibili.
- Se un flag non funziona, controlla `-h`: gli strumenti cambiano spesso.

## Monitoraggio nel tempo

Un asset appena comparso è stato guardato da meno cacciatori: trovare *cosa è cambiato* vale più di rifare tutto da capo. Rilancia la pipeline a intervalli (la policy permettendo) e salva ogni giro in una cartella con la data.

```bash
TODAY="runs/$(date +%F)"; mkdir -p "$TODAY"
# ...esegui la pipeline scrivendo dentro $TODAY/ (subs.txt, live.txt, urls.txt, findings.txt)...

PREV=$(ls -d runs/*/ 2>/dev/null | grep -v "$TODAY" | sort | tail -1)
python3 "$BBH/scripts/diff_run.py" --prev "$PREV" --curr "$TODAY"
```

Mostra solo le righe nuove rispetto al giro precedente, file per file. Dai priorità a: sottodomini nuovi, host tornati vivi, tecnologie cambiate, `findings` nuovi. Il primo giro non ha confronto: è la linea di base.

Per automatizzarlo usa lo scheduler dell'agente o un semplice `cron`, ma solo dove la policy ammette scansioni ricorrenti e con lo stesso rate limit. Non trasformare il monitoraggio in un martellamento continuo del target.

## Dopo la raccolta

Qui si trova il valore, più che lanciando altri scanner:

1. Riduci il rumore: `uro`, poi `unfurl --unique keys` per i parametri.
2. Metti in ordine gli host: ambienti dev/staging, pannelli, API, tecnologie vecchie, pagine diverse dalle altre.
3. Leggi il JavaScript (`jsluice`, `sourcemapper`) per rotte, ruoli e host interni.
4. Proponi 5-10 punti da guardare a mano, ognuno con il motivo. Dai priorità a controllo accessi, IDOR e logica applicativa.

Un risultato di `nuclei` è un'ipotesi: riproducilo a mano prima di chiamarlo bug.

## Quando trovi qualcosa

- Fermati alla prova minima. Niente dati di altri utenti, persistenza, modifica o cancellazione.
- Se compaiono dati personali o segreti, non scaricarli oltre il necessario, oscurali nelle note e avvisa subito l'utente.
- Non usare credenziali trovate per entrare nei sistemi.
- Report: titolo, asset, passi per riprodurre, prova, impatto reale, rimedio. Scrivi una bozza; l'invio lo decide l'utente.
- Non dichiarare una severità che la prova non dimostra.

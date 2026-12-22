# Cuplex – sito

Sito statico di presentazione di Cuplex, con le pagine che servono per l'App Store: informativa sulla privacy,
termini di servizio, supporto e contatti. In italiano (alla radice), inglese (`/en/`), francese (`/fr/`) e spagnolo
(`/es/`), come l'app. Pubblicato con GitHub Pages.

Niente framework né dipendenze: HTML e CSS, più `build.py` (solo libreria standard di Python 3) che mette ogni
pagina nel layout comune e sostituisce i segnaposto. Nessun cookie, nessuna analisi, nessuna risorsa da altri siti.

## Anteprima

```bash
python3 build.py --serve     # genera _site/ e apre http://localhost:8000
```

`build.py` si ferma se un link interno è rotto o se un segnaposto non esiste, ed elenca i segnaposto ancora da
compilare.

## Struttura

| Percorso | Contenuto |
|---|---|
| `content/<lingua>/index.html` | Home: funzioni, privacy, widget, invito a fare da tester |
| `content/<lingua>/plus.html` | Gratis e Plus: confronto tra le due versioni e i tre piani (da tenere allineato a `PlusFeature` e `PlusFreeFeatures` nell'app, vedi `docs/plus.md` di cuplex-ios). **Non pubblicata nella 1.0** (tutta gratuita): torna nella 1.1 annullando il commit che l'ha tolta |
| `content/<lingua>/privacy.html` | Informativa sulla privacy (bozza) |
| `content/<lingua>/terms.html` | Termini di servizio (bozza) |
| `content/<lingua>/support.html` | Supporto, domande frequenti, contatti |
| `content/strings.json` | Testi comuni per lingua: menu, piè di pagina, titoli e descrizioni, nomi dei segnaposto |
| `templates/layout.html` | Layout comune (intestazione, menu, lingue, piè di pagina) |
| `assets/css/site.css` | Stile scuro (oro #E2BC6E, rosa #E2738F), come `DesignSystem/Theme.swift` dell'app |
| `assets/img/` | Logo (`cuplex-lockup.svg` nell'intestazione, `logo.svg` il simbolo), favicon e icone, (le schermate dell'app vanno rifatte dalla build 35, con dati di esempio) |
| `assets/site.webmanifest` | Manifest con le icone 192 e 512 |
| `assets/img/og-image.png` | Immagine 1200×630 per le anteprime social (Open Graph) |
| `site.json` | Titolare, email, link di TestFlight, dominio; `draft` |
| `.github/workflows/pages.yml` | Genera e pubblica su Pages a ogni push su `main`; sulle PR controlla solo la generazione |

## Segnaposto e bozza

I dati non ancora decisi stanno in `site.json` sotto `values`. Un valore `null` diventa nel sito un segnaposto
evidenziato `[…]`; compilato una volta vale per tutte e quattro le lingue. Nei frammenti si usano così:

- `{{controller}}`: il valore come testo;
- `{{mailto:support_email}}`: un link email;
- `{{link:testflight_url}}`: un link;
- `{{root}}`: il percorso relativo alla radice del sito (per le immagini).

Altri punti aperti sono scritti direttamente nei testi legali come `<mark class="todo">[…]</mark>` (valutazioni
del consulente, DPIA, marchio). Con `"draft": true` privacy e termini mostrano in cima la scritta "Bozza".
Con `"draft": false` la generazione fallisce se resta anche un solo segnaposto di `site.json`; i `mark` scritti a
mano vanno tolti dai testi.

Quando si sceglie il dominio: `domain` in `site.json` (crea il file `CNAME`) e `base_url` (per i link tra le
lingue nei motori di ricerca), poi il dominio in Settings → Pages.

## Motori di ricerca e assistenti AI

`build.py` genera da solo, a partire da `base_url` di `site.json`: `robots.txt` (consente tutti i crawler, anche
GPTBot, ClaudeBot, PerplexityBot e Google-Extended, e indica la sitemap), `sitemap.xml` (con `hreflang` per le
quattro lingue), `llms.txt` (riassunto per gli assistenti AI) e, in ogni pagina, `canonical`, `hreflang`, Open Graph,
Twitter Card e, nella home, dati strutturati JSON-LD (Organization, WebSite, MobileApplication). Una pagina nuova va
aggiunta a `PAGES` in `build.py` e a `strings.json`. Quando l'app sarà sull'App Store, aggiungere il link
all'app nei dati strutturati (`downloadUrl`).

## Pubblicazione

Una volta sola: Settings → Pages → Build and deployment → Source: **GitHub Actions**. Da lì ogni merge su `main`
pubblica il sito. Il workflow gira su Linux e dura pochi secondi.

## Aggiornare i contenuti

- Una funzione nuova dell'app va nella home di tutte e quattro le lingue, descritta come in `docs/` di cuplex-ios:
  niente funzioni che l'app non ha.
- Un cambio nei dati trattati dall'app (nuovi campi, servizi, permessi) va nell'informativa di tutte le lingue,
  aggiornando `last_updated` in `site.json`.
- I nomi di menu e pulsanti citati devono essere quelli dell'app nella stessa lingua (`Localizable.xcstrings`).
- Le schermate vengono dal simulatore con dati di esempio: mai dati reali.

## Regole

Come cuplex-ios: branch da `main` e pull request con merge squash; commit in inglese
`tipo(ambito): gitmoji descrizione` (ambiti `site`, `legal`, `ci`).

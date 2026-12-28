# App Italiano — Architettura

## ⚙️ Workflow merge (preferenza dell'utente)
Quando l'utente chiede una modifica, dopo aver finito (commit + push + apertura PR) **fai tu il merge della PR senza chiedere conferma**: porta la PR da draft a "ready" e fai squash-merge su `main`. **Non chiedere "vuoi che faccia il merge?"** — è già autorizzato in modo permanente. Comunica solo l'esito (PR mergiata + link). Se invece qualcosa è ambiguo o rischioso nel *contenuto* della modifica, chiedi pure prima di procedere; l'auto-merge riguarda solo il passaggio finale di integrazione.

> ## ⚠️ REGOLA №1 — leggere prima di toccare qualsiasi cosa
> L'app installata sul telefono dell'utente è **solo `index.html`**: ogni funzionalità va implementata lì. In passato esistevano pagine prototipo standalone (`frasi.html`, `flashcard.html`, `fonetica.html`, `grammatica.html` + `app.js`/`style.css`): una feature finì per sbaglio lì dentro e l'utente non la vide mai, quindi sono state **eliminate**. **Non ricrearle** e non aggiungere nuove pagine HTML separate: tutto vive in `index.html`.

## Cos'è
PWA per imparare l'italiano a livello **B2–C1**, per chi parla inglese: l'interfaccia è in
inglese, i contenuti in italiano con traduzione. È costruita sul modello dell'app di russo
(`andrisis2/russo`): ripasso quotidiano misto, SRS, XP e livelli, analisi parola per parola
(«Explain»), tocca-e-traduci su ogni testo, tutor AI a voce.

L'estetica è quella dell'Italia: in testa alla home un panorama dipinto di Firenze da Piazzale
Michelangelo che cambia con l'ora (alba, giorno, tramonto, notte; nel tema scuro sempre notte),
sullo sfondo la Val d'Orcia dipinta, motivi decorativi (maiolica, rosone, meandro, cotto) e oltre 140
illustrazioni **realistiche ad acquarello leggero** di monumenti, paesaggi e piatti (vedi
«Immagini»). L'utente **non** vuole né la striscia tricolore né l'orlo ad archi («grechina»)
sotto la testata o sulla scheda del ripasso: non rimetterli.

Dal 27/12/2026 il percorso di ogni giorno è **«Un giorno alla volta»** (sorgenti in `giorni/`, vedi
sotto): grammatica + parole, **senza** storie di città. I contenuti nuovi vanno lì. Il programma è di
**96 giorni in 12 tappe** e si pubblica una tappa alla volta: prima di scrivere, leggere **`giorni/STATO.md`**
(a che punto siamo, che cosa è stato chiesto) e `giorni/PROGRAMMA.md`.
Il corso precedente, «Un anno in Italia» (sorgenti in `corso/`), è completo e resta nella scheda Theory.

## File

| File | Ruolo |
|------|-------|
| `index.html` | **L'intera app**: CSS, sprite SVG (icone + illustrazioni) e tutto il JS. Carica i dati da `knowledge.json`, `corso.json` e `giorni.json`. |
| `knowledge.json` | Contenuti di riferimento: dizionario, verbi, grammatica, palestra, atlante, letture, dialoghi (vedi sotto). |
| `giorni/` | **I sorgenti di «Un giorno alla volta»**: `gNNN.txt` (un giorno per file), `FORMATO.md` (come si scrive), `STATO.md`, `PROGRAMMA.md`. |
| `giorni.json` | **Generato** da `tools/build_giorni.py`: non modificarlo a mano. |
| `corso/` | **I sorgenti del corso in 365 giorni**: `PROGRAMMA.md` (piano dei giorni e del romanzo), `FORMATO.md` (come si scrive un giorno), `STATO.md`, `moduli.txt`, `s01.txt` … `s52.txt` (una settimana per file), `regioni.txt`, `parole_ok.txt`. |
| `corso.json` | **Generato** da `tools/build_corso.py`: non modificarlo a mano. |
| `tools/build_corso.py` | Costruisce `corso.json` dai sorgenti e controlla tutto (vedi «Il corso»). |
| `sw.js` | Service Worker **network-first**. Se cambia l'elenco `ASSETS`, incrementare `CACHE` (`italiano-b2-vN`). |
| `manifest.json` | Manifest PWA (tema crema `#f6f2ec`). |
| `icon.png` / `apple-touch-icon.png` / `icon.svg` | Icona: lo stivale color crema su fondo terracotta. |
| `splash.jpg`, `splash-desktop.jpg`, `splash-ios/` | Schermata d'avvio (web e iOS). |
| `andrea.jpg` | Avatar del tutor AI «Andrea». |
| `img/` | Illustrazioni dipinte (`luoghi/`, `cielo/`, `sfondo.webp`) e `credits.json` (vedi «Immagini»). |
| `tools/dipingi.py` | Strumento offline (Python) che trasforma una foto di Wikimedia Commons in un'illustrazione dell'app. Non fa parte dell'app. |

## Struttura di `index.html`
Il JS è diviso in sezioni, nell'ordine in cui compaiono nel file:

| Sezione | Contenuto principale |
|---------|----------------------|
| core | `$`, `esc`, `ic()` (icone), `speak`/`pickVoice` (TTS), SRS (`italiano_srs_v1`), impostazioni, XP (`xpTotale`), attività giornaliera, errori |
| lingua | articoli (`articolo`, `articoloInd`), genere/plurale (`genereDi`, `pluraleDi`), motore di coniugazione (`conjForm`, `coniugaRegolare` per i verbi regolari -are/-ire), indice di tutte le forme (`indiceForme`), `analizzaParola(tok, ctx)` (forme, clitici, forme tronche, superlativi -issimo, avverbi -mente, numeri in lettere e romani, ordinali, sigle, nomi propri), `paroleVicine(testo)` + `pesoAnalisi` (gli omografi si scelgono dalle parole vicine: vedi «Analisi delle parole»), `tokenizza`, `PAROLE_FUNZIONE` |
| ui | `renderHome()` (tab Practice/Theory, scheda «Install the app»), `installaApp()` / `guidaInstallazione()` (installazione: prompt nativo su Android/desktop, guida passo-passo Condividi → «Aggiungi a Home» su iPhone, dove non esiste un prompt), `start(mode)` (router), `header`, `navigateTo` (back), `illIMG(id, piccola)` (le illustrazioni), `aggiornaCielo()` (panorama in testa secondo l'ora e il tema) |
| spiega | `spiega(it, en)`: il bottom-sheet «Explain» con l'analisi parola per parola e i perché del modo verbale |
| vocab | `runVocabolario()` (dizionario + ricerca online), `runVerbi()`, `runVerboDetail()` |
| esercizi | flashcard (`pickFlashTopic`, `runFlash`), scrittura, coniugazione (`runConjugation`), frasi (`runPhrase`, `runComponi`, `runDettatoFrasi`), «My exercises» |
| daily | `runDaily()`: ripasso quotidiano misto (parole, verbo, frasi, grammatica, articoli, falso amico, atlante) |
| dialoghi | `runDialoghi`, `runDialogo`, `runRecita` (recita col microfono), `runDlgQuiz`, frasario (`runFrasario`) |
| cultura | `testoCliccabile` + `popParola` (tocca-e-traduci), letture (`runLetture`, `runLettura`, `runAscolto`), `runCultura`, proverbi, parole trappola, modi di dire, pop, `runAnatomia` |
| atlante | `runAtlante(cat)` (monumenti, paesaggi, cibo, con ricerca per nome/città/regione), `runLuogo`, `runAtlasQuiz` |
| palestra | `runPalestra`, `runGymTopic`, `runGymQuiz`, `runArticoli`, giochi (`runGiochi`, memory, `runLampo`) |
| percorso | «Grand Tour d'Italia»: 12 tappe da Torino a Palermo (`runPercorso`, `runTappa`, `avviaPasso`, `passoCompletato`) |
| corso | «Un anno in Italia»: stato e scelta degli esercizi, attività, sessioni, pagina del giorno (`runGiorno`), panoramica (`runCorso`), passi (`runStoria`, `runLezioneCorso`, `runParoleNuove`, `runEserciziCorso`, `runCostruisciGiorno`, `runRipassoCorso`, `runParlane`, `runRiepilogo`, `runTestCorso`, `runToccaATe`), `runCostruisci` (frasi da costruire, anche fuori dal giorno), `runRomanzo`, `runRegioni`/`runRegione` (mappa e passaporto), `runScritti` |
| giorni | «Un giorno alla volta»: stato, scelta delle frasi (`frasiPer`), valutazione (`valutaRisposta`), pagina del giorno (`runGiornata`), regola, elenco, testo, esercizi (`runFrasiGiorno`), `makeGiorniHero` (home) |
| progressi | `runProgressi` (statistiche, traguardi), `runImpostazioni` (tema, voce, backup, aggiornamento), `runCrediti` (crediti delle immagini) |
| andrea | tutor AI «Andrea» (Gemini, chiave in `sofia_gemini_key`): `runAndrea`, `AndreaSession` |
| boot | carica `knowledge.json`, `montaVoci`, registra il SW |

Modalità di `start(mode)`: `daily, esercizi, flash, write, conj, frasi, palestra, ascolto, giochi,
stats, andrea, vocab, verbi, dialoghi, frasario, cultura, atlante, ref, idiomi, pop, anatomia,
percorso, settings, proverbi, memory, lampo, articoli, phrase, compose, letture, giorni`, e quelle del vecchio corso:
`corso, traduci, romanzo, regioni, scritti`.

### Chiavi localStorage (da non rinominare: contengono i progressi dell'utente)
`italiano_srs_v1`, `italiano_user_items`, `italiano_esercizi_v1`, `italiano_settings_v1`,
`italiano_extra_v1`, `italiano_activity_v1`, `italiano_errori_v1`, `italiano_memory_best_v1`, `italiano_install_nascosto` (scheda «Install» chiusa: torna dopo 30 giorni),
`italiano_giorni_v1` («Un giorno alla volta»: passi, frasi risolte, errori per punto), `italiano_giorni_sess_v1` (esercizi lasciati a metà), `italiano_corso_v1` (giorno corrente, passi fatti, risultati dei test), `italiano_corso_sess_v1` (sessioni lasciate a metà), `italiano_scritti_v1` (i testi di «Tocca a te»), `italiano_traduci_v1` (impostazioni di Costruisci),
`sofia_*` (tutor: il nome storico è rimasto), `flashDir`, `scritturaModo`. Il backup
esporta tutto ciò che inizia con `italiano_` / `sofia_` tranne la chiave API.

## Il percorso di ogni giorno: «Un giorno alla volta»

Ogni giorno due piccole sezioni: **grammatica** (una regola, poi 20 frasi da completare a memoria, mai
con le opzioni) e **parole** (elenco → testo → 10 scelte difficili → frasi da completare). In fondo «Altre 10».

- Si modifica `giorni/gNNN.txt` seguendo `giorni/FORMATO.md`, poi `python3 tools/build_giorni.py` finché
  non ci sono avvisi; commit **sia** dei sorgenti **sia** di `giorni.json`.
- **Una frase risolta non si chiede mai più** (`italiano_giorni_v1` → `ok`); una sbagliata torna finché non è
  risolta, poi arriva una frase **nuova** sullo stesso punto, presa dalla riserva. I giorni dopo ripassano
  punti e parole solo con frasi nuove. Non cambiare questo comportamento: è stato chiesto espressamente.
- L'interfaccia di questa sezione è in **italiano** (il resto dell'app resta in inglese); niente russo.
- Gli id nascono dal testo della frase: se la frase cambia, per l'app è una frase nuova.
- Una risposta giusta ma non cercata (`a`), un accento dimenticato o una lettera sbagliata danno un altro tentativo.

## Il corso precedente: «Un anno in Italia», 365 giorni

Per chi ha **già un B2** e vuole arrivare al C1 e oltre: un viaggio da Torino a Torino attraverso le
venti regioni, 13 moduli × 4 settimane. Sei giorni di lezione (storia vera → lingua → parole →
esercizi → **Costruisci**, frasi dall'inglese all'italiano → ripasso → Parlane) e il settimo di
ripasso (un episodio del romanzo «Diciannove cartoline», riepilogo, quiz, «Tocca a te»); ogni 28
giorni il test del modulo, il giorno 365 l'esame e il diploma. Nessun giorno è bloccato.

**Come si modifica**
1. Si cambia il sorgente della settimana (`corso/sNN.txt`) seguendo `corso/FORMATO.md`.
2. `python3 tools/build_corso.py --solo NN` (controlli: sezioni mancanti, parole introdotte due
   volte, parole del giorno assenti dalla storia, opzioni ripetute, rimandi e immagini inesistenti,
   accenti, ortografia con hunspell: `apt install hunspell hunspell-it hunspell-en-gb`).
3. Zero avvisi, poi commit **sia** dei sorgenti **sia** di `corso.json`.

- Una parola si introduce **una sola volta** in tutto l'anno; gli id degli esercizi nascono dal testo
  italiano (cambiare una frase ne azzera il ripasso).
- **I fatti devono essere veri**: date, nomi e numeri si controllano; le leggende si dicono leggende.
- Le spiegazioni sono in inglese fino alla settimana 24, in italiano dalla 25.
- Un giorno che manca non rompe niente: l'app dice che è ancora da scrivere.
- `integraCorso()` unisce le parole del corso a `DB.voci` e calcola indici e regioni.
- Le **venti schede delle regioni** (storia, date, gente, tavola, parole) stanno in `corso/regioni.txt`
  e finiscono in `corso.json` → `regioni`; `python3 tools/build_corso.py --solo regioni` le controlla.
  In app: `runRegioni`, `runRegione(id)`, `runQuizRegioni` (di che regione è?), `runQuizRegione(id)`.
- Un giorno può avere la foto di un altro luogo (l'elenco è in `corso/STATO.md`): per questo ogni
  immagine in testa al giorno porta la targhetta con il nome di quello che si vede (`targaLuogo`),
  e un tocco apre la sua scheda nell'Atlante.

## Struttura di `knowledge.json`

```
{
  "meta":        { project, level, version, updated },
  "dizionario":  [{ id, it, en, pos, tag[], g ('m'|'f'|'mf'), pl?, gpl?, livello? ('C1') }],  // parole da studiare (flashcard)
  "lessico":     [{ id 'x…', it, en, pos, g?, pl?, np? }],   // parole di base e specialistiche: solo per l'analisi, NON nelle flashcard
                 // np: true = nome che esiste solo al plurale (gli occhiali, le nozze): `pl` ripete la stessa parola
  "verbi":       [{ inf, en, gruppo, coniugazioni{ 'indic.pres': [6 forme], … }, pp, aux, ger?, rifl? }],
  "frasi":       [{ id, it, en, tag, difficolta (1|2|3) }],
  "riferimento": [ sezioni di grammatica ],
  "palestra":    [{ id, titolo, livello, ref, teoria[], domande[] }],   // palestra di grammatica
  "percorso":    [{ id, citta, tema, passi[{ t, … }] }],               // Grand Tour
  "letture":     [{ id, titolo, frasi[{it,en}], glossario{}, domande[] }],
  "dialoghi":    [{ id, titolo, ruoli, battute[], parole[], nota }],
  "frasario":    [{ id, it, en, cat, reg, nota }],
  "luoghi":      [{ id, cat ('monumento'|'natura'|'cibo'), nome, dove, regione?, citta?, ill, indizio, testo, en, parole, curiosita }],
                 // citta = una tappa del Grand Tour: il luogo compare nella pagina di quella tappa
  "cultura", "proverbi", "falsiAmici", "anatomia", "modididire", "pop"
}
```
- In app `DB.voci` è costruito da `montaVoci()`: `dizionario` + le parole salvate dall'utente.
- I verbi regolari del dizionario e del lessico che non sono in `verbi` vengono coniugati
  automaticamente (`verbiAuto()`); i verbi in -ere e gli irregolari vanno messi in `verbi`.
- Il file si modifica aggiungendo o cambiando le singole righe: non riscriverlo tutto con uno script
  (cambierebbero la formattazione e il diff di tutto il file).
- `luoghi[].ill` e `percorso[].ill` sono id di immagini in `img/luoghi/` (`<ill>.webp` e `<ill>-s.webp`).

### Analisi delle parole (tocca-e-traduci ed «Explain»)
Ogni parola di ogni testo si tocca e si traduce. Se una parola delle storie resta senza traduzione,
va aggiunta in `lessico` (o in `verbi`), non risolta con un caso speciale nel codice.
- `paroleVicine(testo)` dà a ogni parola quella prima e quella dopo (`prev` è `undefined` all'inizio
  di frase; `next` è `''` alla fine). `analizzaParola(tok, {prev, next, glossario})` raccoglie tutte
  le analisi possibili e `pesoAnalisi` le ordina, punteggio basso per primo: accordo con l'articolo
  (`ACCORDO`), nome dopo le preposizioni, infinito dopo «per / a / di», participio dopo l'ausiliare…
- Il fumetto mostra il senso scelto e sotto «elsewhere also: …» con gli altri possibili.
- Una regola nuova sposta migliaia di parole: prima di tenerla, confrontare l'analisi di tutte le
  storie prima e dopo, e leggere le differenze.

## Immagini
Le illustrazioni sono **foto libere di Wikimedia Commons con un tocco d'acquarello appena
percettibile**. L'utente l'ha chiesto tre volte, sempre più netto: «molto più realistiche delle
vecchie SVG minimali, ma non foto», poi «devono essere **nitide**, l'effetto acquarello ci sta ma
non troppo», infine «sull'Atlante metti immagini **a fuoco e non sfocate**». Quindi `dipingi.py`
lavora la foto (1920 px) a doppia risoluzione con un filtro di Kuwahara minuscolo, tiene quasi
tutto il dettaglio, scalda i colori e rende nitido dopo il ridimensionamento.
**Non** tornare a un effetto pittura più forte né a file più piccoli: sul telefono (3×) risultano
sfocati. Scegliere foto **nitide** (meglio se «Quality images» / «Featured pictures» di Commons),
larghe almeno ~2000 px: una foto morbida resta morbida.
- `img/luoghi/<ill>.webp` (1440×900) e `<ill>-s.webp` (720×450, per le schede dell'Atlante e le
  miniature: una scheda della griglia su un telefono 3× è larga ~520 pixel reali):
  `<ill>` è `luoghi[].ill` / `percorso[].ill` di `knowledge.json`. `piazza.webp` è la scena di Cultura.
- `img/cielo/{alba,giorno,tramonto,notte}.webp`: il panorama in testa alla home.
- `img/sfondo.webp`: la Val d'Orcia sullo sfondo (nel tema scuro scurita via CSS).
- `img/credits.json`: autore, licenza e link di ogni immagine, mostrati in Settings → Image credits.
  **Obbligatorio** per le licenze CC BY / CC BY-SA: ogni immagine nuova deve avere la sua voce.

Per aggiungere o rifare un'immagine (scrive anche la voce in `credits.json`):
```
pip install numpy opencv-python-headless
python3 tools/dipingi.py "File:<titolo su Commons>.jpg" <ill> --nome "Nome del luogo" [--focus X Y]
python3 tools/dipingi.py "File:<...>.jpg" giorno --cielo
python3 tools/dipingi.py --rifai [ill ...]     # rifà le immagini da credits.json (foto + "focus")
```
Commons limita molto le richieste (risponde 429 con `Retry-After`): `dipingi.py` aspetta e riprova;
chiedere solo le misure standard delle miniature (1920, 3840…).
Usare solo foto con licenza libera (CC0, pubblico dominio, CC BY, CC BY-SA), orizzontali e
senza folla. Se si aggiunge un luogo nuovo, aggiungere la sua miniatura `-s.webp` all'elenco
`ASSETS` di `sw.js` e incrementare `CACHE`.

## Service Worker: come arrivano gli aggiornamenti

`sw.js` usa una strategia **network-first**: ogni richiesta prova prima la rete (con `cache: 'no-cache'`, che rivalida la cache HTTP) e usa la cache solo se offline. Quindi:

- **Non serve** incrementare la versione cache a ogni deploy: gli utenti ricevono le modifiche al primo caricamento online.
- Il bump di `CACHE` (`italiano-b2-vN`) serve solo quando cambia l'array `ASSETS` o si vuole forzare la pulizia delle cache vecchie.
- **Non tornare a cache-first** in `sw.js`: in passato causava app bloccate sulla versione vecchia per sempre (l'unico modo per aggiornare era il bump manuale, facile da dimenticare).
- Il bottone "Update app" nelle impostazioni (`forceUpdate`) deregistra il SW, svuota le cache e ricarica con query `?fresh=<timestamp>` per bypassare anche la CDN di GitHub Pages (che cachea per ~10 minuti). Non usare `location.reload(true)`: il parametro è ignorato dai browser moderni e ricarica dalla cache HTTP.

> Nota: dopo un push su `main`, il deploy su GitHub Pages (workflow `deploy.yml`) impiega ~1-2 minuti, e la CDN può servire file vecchi fino a ~10 minuti. Se un utente preme "Update app" subito dopo un push, il cache-buster aggira la CDN, ma il deploy deve comunque essere finito.

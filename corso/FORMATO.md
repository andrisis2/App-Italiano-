# Come si scrive una settimana del corso

Un file per settimana: `s01.txt` … `s52.txt` (il giorno 365 sta in `s52.txt`). Testo semplice in UTF-8.
`python3 tools/build_corso.py` controlla tutto e genera `corso.json` (da **non** modificare a mano).
Il piano dei giorni, il romanzo e i personaggi sono in `PROGRAMMA.md`.

## Regole di qualità
- Chi studia parla inglese e **sa già l'italiano (B2)**: niente cose ovvie, niente frasi da turista.
- **I fatti devono essere veri** (date, nomi, numeri): nel dubbio si controlla o si toglie. Le leggende si dicono leggende.
- Italiano naturale e impeccabile, traduzioni in inglese britannico naturale (non letterali).
- Ogni parola del corso si introduce **una sola volta** in tutto l'anno. Meglio espressioni e collocazioni che parole isolate.
- Le parole del giorno compaiono nella storia, segnate con `*asterischi*` nella forma in cui sono usate.
- La struttura del giorno compare almeno tre volte nella storia, poi negli esercizi e nelle frasi da costruire.
- Spiegazioni in inglese fino alla settimana 24, **in italiano dalla 25** (semplice e chiaro).
- Virgolette «caporali», apostrofo dritto ('), accenti giusti (perché, è, può, né).

## Testata
```
# Settimana 1 | Torino, la prima capitale | Telling the past | Piemonte
```
numero | titolo | tema di lingua (EN) | regione (o `Italia` per le settimane senza una regione)

## Un giorno di lezione
```
## 1 | Una città di portici e caffè | Passato prossimo o imperfetto?
img: mole                       illustrazione (img/luoghi/<id>.webp)
goal: Choose the right past tense without thinking twice.
breve: **Passato prossimo** = …  (2–3 righe: i punti chiave, tornano nel riepilogo della settimana)
vedi: gym:g07, ref:r014, luogo:mole, dialogo:d01, lettura:l01, cultura:c01
parla: Una domanda aperta in italiano, da discutere con Andrea
reg: Lazio                      (solo se il giorno è in una regione diversa da quella della settimana)
ok: nun er 'ndo magna           (solo se serve: parole fuori dizionario ammesse solo quel giorno: dialetto, gergo)

### Storia
Frase in italiano con una *parola del giorno*. = English sentence.
(riga vuota = nuovo capoverso)
? Domanda in italiano {giusta | sbagliata | sbagliata} // why (EN, facoltativo)

### Lingua
markdown leggero: **grassetto**, *esempi in italiano* (si toccano), elenchi, tabelle |, riquadri >, sottotitoli ####
---                             (separa le pagine)

### Parole
farsi notare = to attract attention [v; nota facoltativa]

### Esercizi
### Costruisci
```
Tipi di parola: `m f mf mp fp` (nomi), `v agg avv cong prep pron`, `espr` (espressione, collocazione), `inter`, `nome`.

### Esercizi (9–10 al giorno)
```
? Frase con ___ {giusta | sbagliata | sbagliata} = traduzione // perché
> Consegna o frase con ___ → risposta / altra risposta = traduzione // perché     (da scrivere)
~ Frase da ricomporre = traduzione
@ Frase che si ascolta → domanda in italiano {giusta | sbagliata} = traduzione
! Frase con un errore → parte sbagliata > parte giusta = traduzione della frase giusta // perché
& a = b | c = d | e = f | g = h                                                  (da abbinare)
```
### Costruisci (6 al giorno): dall'inglese all'italiano
```
Italiano | alternativa | alternativa = English // nota
```

## Il settimo giorno (ripasso; ogni 28 giorni anche il test del modulo)
```
## 7 | Ripasso della settimana 1
img: mole

### Romanzo | 1 | La scatola di latta | Torino
Frase = Translation
? Domanda {giusta | sbagliata | sbagliata}

### Costruisci
### Tocca a te | Primo giorno in città
it: La consegna in italiano.
en: The same in English.
- cosa deve esserci (EN)
modello: Un testo di 80–120 parole.
```
Il riepilogo, il quiz della settimana e il test del modulo si compongono da soli.

## Le schede delle regioni (`regioni.txt`)
Una scheda per regione, nell'ordine del viaggio. Si aprono dalla mappa («The twenty regions») e dai
giorni del corso; dalle righe nascono i due quiz («Which region?» e «How well do you know it?»).
```
## piemonte | Piemonte
capoluogo: Torino
abitanti: 4,3 milioni di abitanti
ill: mole                                          (facoltativa: img/luoghi/<ill>.webp)
ok: parole che il dizionario non conosce           (facoltativa, separate da spazi)
motto: Detto o verso | in italiano, o da dove viene = English

- Frase = Translation                              (la storia; una riga vuota prima = nuovo capoverso)
* 1563 | che cosa succede = English                (5–8 date)
@ Nome | chi era = English                         (4–6 persone)
% piatto | com'è = English                         (3–5 piatti)
" parola | che cosa vuol dire = English            (3–5 parole di dialetto o d'uso locale)
```
In fondo a una riga ` ~ toscana, sud` dice per quali altre regioni l'indizio andrebbe bene lo stesso
(Marco Polo e la Liguria, i cavatelli e tutto il Sud): il quiz non le offre come risposte sbagliate.
Valgono gli id delle regioni e `nord`, `centro`, `sud`. Un indizio che nomina la propria regione viene
saltato da solo. Controllo: `python3 tools/build_corso.py --solo regioni`.

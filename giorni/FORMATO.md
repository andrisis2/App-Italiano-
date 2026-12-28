# Come si scrive un giorno di «Un giorno alla volta»

Un file per giorno: `giorni/gNNN.txt`. Poi `python3 tools/build_giorni.py`, che controlla tutto e
scrive `giorni.json` (mai a mano). Zero avvisi, poi commit dei sorgenti **e** di `giorni.json`.

```
# Giorno 2
img: piazza                      (un'immagine di img/luoghi/)
minuti: 30

## Grammatica: Titolo
sotto: una riga che dice di che cosa si parla
### Regola                       (markdown; le pagine sono divise da una riga ---; 2 o 3 pagine)
### Punti                        (chiave: la spiegazione breve che si legge dopo un errore)
### Frasi                        ([punto] Testo {risposta/altra risposta|suggerimento|valide ma non cercate}. :: nota)
### Riserva                      (come sopra: le «altre 10» e le frasi nuove dopo un errore)
### Ripasso                      (dal giorno 2: [1.op] = il punto «op» del giorno 1, frasi NUOVE)

## Parole: Titolo
sotto: …
### Elenco                       (parola | inglese | tipo | nota in italiano)
### Testo: Titolo                (frase con *parola* o *forma=parola* || traduzione; riga vuota = paragrafo)
                               («@Nome: battuta» = dialogo · «= titoletto» · «- voce» = elenco, per le ricette)
### Scelte                       ([parola] frase con ___ | giusta | sbagliata ; sbagliata ; sbagliata || perché)
### Frasi / ### Riserva / ### Ripasso     ([parola] …; ripasso = [1.viziare])
```

## Quanto
- Grammatica: **20 frasi** al giorno (16 nuove + 4 di ripasso dal giorno 2; il giorno 1 ne ha 20), e una
  riserva di almeno 30, almeno due per punto.
- Parole: **10–12 parole**, un testo di 150–200 parole che le usa tutte, 10 scelte, 12 frasi da completare
  (una per parola) + 3 di ripasso, e una riserva di due frasi per parola.

## Le regole
1. **Nella grammatica mai opzioni**: si scrive a memoria. Con i verbi si dà l'infinito fra parentesi, con le
   preposizioni niente.
2. **Le scelte del lessico sono difficili**: collocazioni, una sola è giusta e le altre sembrano giuste
   (*fare / dare / prendere / mettere il bis*). Ma l'errore deve essere un errore vero: se anche un'altra
   opzione si può dire, si cambia. Nei casi dubbi si guarda il dizionario.
3. **Nessuna domanda di comprensione** sul testo.
4. **Nessuna frase si ripete**, in nessun giorno: il build lo controlla.
5. Si insiste su quello che è **diverso dallo spagnolo** (poi dall'inglese), sulle eccezioni e sul livello B2+.
   Quello che è uguale si salta.
6. Tutto in **italiano**: regole, note, pulsanti. L'inglese solo nell'elenco delle parole, nella traduzione del
   testo e come suggerimento nelle frasi del lessico. Lo spagnolo fra «virgolette».
7. Se una risposta diversa è giusta, si scrive: o fra le risposte (`/`) o fra le «valide ma non cercate» (terzo campo).
8. Una parola nuova si introduce una volta sola. I fatti (documenti, date, prezzi) si controllano.
9. **Il testo cambia tipo** secondo il tema: articolo, racconto, dialogo allo sportello o dal medico, ricetta vera,
   e-mail, annuncio, diario, recensione. Dev'essere vita vera, con un po' di umorismo, e servire a qualcosa.
10. Le parole dei testi e delle frasi che l'app non sa tradurre vanno in `lessico` (`knowledge.json`).

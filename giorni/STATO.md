# «Un giorno alla volta»: a che punto siamo

**Il percorso è completo: tutti i 96 giorni, in 12 tappe, sono scritti e pubblicati.** Il programma è in `PROGRAMMA.md`; i
titoli delle tappe che si leggono nell'app sono in `tappe.txt` (l'ultimo numero è il totale dei giorni).
Per correggere un giorno si cambia il suo `gNNN.txt`; se un giorno si volesse allungare il percorso, si aggiungono i file
e si aggiorna `tappe.txt`: finché mancano giorni, l'app dice «i prossimi arrivano presto».

## Che cosa è stato chiesto
Per chi impara (livello B2, spagnolo e inglese alle spalle):
- la vita in una famiglia italiana, l'università (traduzione), il lavoro in Italia; alla fine del percorso si arriva
  vicino al **C1**, con una base solida per prepararsi a un esame.
- I primi tre giorni sono piaciuti così come sono: **stesso sistema, stessa difficoltà** (può salire piano piano).
- **Tutti gli argomenti di grammatica**, anche quelli che si sanno già più o meno: la regola principale **e le eccezioni**.
  Punti deboli: accordo e finali difficili, congiuntivo, preposizioni con e senza articolo, tempi del passato.
- Un argomento diverso ogni giorno, o uno che nasce dal precedente; i più difficili tornano più volte.
- Il numero dei giorni è libero: né pochi né troppi, non deve durare anni.
- Testi di vita vera, di tipi diversi: ricette di piatti famosi, dialoghi in Questura e all'anagrafe, visite mediche,
  la settimana bianca, e così via. I temi possono tornare sotto un altro aspetto.
- Niente storie di città, niente domande di comprensione, niente opzioni nella grammatica, niente frasi ripetute.

## Come si controlla un giorno nuovo
1. `python3 tools/build_giorni.py`: nessun avviso.
2. Nel browser: ogni risposta è accettata, ogni parola dei testi si traduce (se no va in `lessico`), una giornata si gioca
   dall'inizio alla fine senza ripetizioni.
3. Le opzioni sbagliate delle «Scelte» devono essere sbagliate davvero; i fatti vanno controllati.

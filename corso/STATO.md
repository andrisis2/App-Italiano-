# A che punto è il corso

| Settimane | Stato |
|---|---|
| 1–4 (modulo 1: Piemonte, Valle d'Aosta, Liguria) | scritte, controllate, provate |
| 5–52 | da scrivere seguendo `PROGRAMMA.md` |

Come si va avanti: si legge il blocco della settimana in `PROGRAMMA.md`, si scrive `corso/sNN.txt`
(modello di stile: `s01.txt` … `s04.txt`), si lancia `python3 tools/build_corso.py --solo NN` finché
non ci sono avvisi, si prova nel browser, si fa commit di sorgenti e `corso.json` e si aggiorna questa
tabella.

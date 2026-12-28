#!/usr/bin/env python3
"""Costruisce giorni.json («Un giorno alla volta»: ogni giorno grammatica + parole) dai sorgenti in giorni/.

    python3 tools/build_giorni.py

I sorgenti sono giorni/g001.txt, g002.txt… (un giorno per file, formato in giorni/FORMATO.md).
Controlli: sezioni e quantità, uno spazio solo per frase, frasi e parole ripetute in tutto il percorso,
opzioni ripetute, punti e parole inesistenti, parole che non compaiono nel testo o senza esercizi,
accenti e, se c'è hunspell, l'ortografia. Con un avviso il file si costruisce lo stesso, ma va corretto.
"""
import datetime, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_corso import hash36, hunspell, norm, ACCENTI, ELISE, TOKEN

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = os.path.join(ROOT, 'giorni'), os.path.join(ROOT, 'giorni.json')
MINIMO = {'gr.frasi': 16, 'gr.riserva': 30, 'pa.scelte': 8, 'pa.riserva': 20}
TIPI = {'nome', 'verbo', 'aggettivo', 'avverbio', 'espressione', 'connettivo'}

avvisi = []
def avviso(f, n, msg): avvisi.append(f'{f}:{n}  {msg}')

SPAZIO = re.compile(r'\{([^}]+)\}')
def frase(f, n, riga):
    """[punto] Testo con {risposta/altra|suggerimento|valide ma non cercate}. :: nota"""
    m = re.match(r'\[([^\]]+)\]\s+(.+)$', riga)
    if not m: avviso(f, n, f'riga non capita: {riga[:50]}'); return None
    punto, corpo = m.groups()
    corpo, _, nota = (x.strip() for x in corpo.partition(' :: '))
    gap = SPAZIO.findall(corpo)
    if len(gap) != 1: avviso(f, n, f'{len(gap)} spazi invece di uno'); return None
    pezzi = [x.strip() for x in gap[0].split('|')]
    lista = lambda k: [x.strip() for x in pezzi[k].split('/') if x.strip()] if len(pezzi) > k else []
    e = {'id': hash36(corpo), 'p': punto, 'q': SPAZIO.sub('___', corpo), 'r': lista(0)}
    if not e['r']: avviso(f, n, 'manca la risposta')
    if len(pezzi) > 1 and pezzi[1]: e['s'] = pezzi[1]
    if lista(2): e['a'] = lista(2)
    if set(e['r']) & set(e.get('a', [])): avviso(f, n, 'la stessa risposta è giusta e «non cercata»')
    if nota: e['n'] = nota
    return e

def scelta(f, n, riga):
    """[parola] Testo con ___ | giusta | sbagliata ; sbagliata ; sbagliata || spiegazione"""
    m = re.match(r'\[([^\]]+)\]\s+(.+?)\s\|\s(.+?)\s\|\s(.+?)\s\|\|\s(.+)$', riga)
    if not m: avviso(f, n, f'scelta non capita: {riga[:50]}'); return None
    w, q, ok, no, nota = m.groups()
    no = [x.strip() for x in no.split(';')]
    if q.count('___') != 1: avviso(f, n, 'ci vuole uno spazio ___')
    if len(no) != 3 or len({x.lower() for x in no + [ok]}) != 4: avviso(f, n, f'ci vogliono 4 opzioni diverse: {ok}, {no}')
    return {'id': hash36(q + '|' + ok), 'p': w, 'q': q, 'ok': ok, 'no': no, 'n': nota}

def leggi(fn):
    f, d, testa, sez, blocchi, righe = os.path.basename(fn), {}, None, None, {}, []
    for n, r in enumerate(open(fn, encoding='utf-8').read().split('\n'), 1):
        m = re.match(r'# Giorno (\d+)$', r)
        if m: d['g'] = int(m.group(1)); continue
        m = re.match(r'## (Grammatica|Parole): (.+)$', r)
        if m: testa, sez = 'gr' if m.group(1) == 'Grammatica' else 'pa', None; d[testa] = {'titolo': m.group(2)}; continue
        m = re.match(r'### (Regola|Punti|Frasi|Riserva|Ripasso|Elenco|Testo|Scelte)(?:: (.+))?$', r)
        if m and testa:
            sez = f'{testa}.{m.group(1).lower()}'; blocchi[sez] = []
            if m.group(2): d[testa]['testoTitolo'] = m.group(2)
            continue
        if sez: blocchi[sez].append((n, r)); continue
        m = re.match(r'(img|minuti|sotto): (.+)$', r)
        if m: (d[testa] if testa else d)[m.group(1)] = int(m.group(2)) if m.group(1) == 'minuti' else m.group(2)
        elif r.strip(): avviso(f, n, f'riga fuori posto: {r[:50]}')
    for t in ('gr', 'pa'):
        if t not in d: avviso(f, 0, f'manca la parte {t}'); return None
    B = lambda k: [(n, r.strip()) for n, r in blocchi.get(k, []) if r.strip()]
    G, P = d['gr'], d['pa']
    G['regola'] = [x.strip() for x in re.split(r'\n---\n', '\n'.join(r for _, r in blocchi.get('gr.regola', []))) if x.strip()]
    G['punti'] = dict(r.split(': ', 1) for _, r in B('gr.punti'))
    for t in ('gr', 'pa'):
        for k in ('frasi', 'riserva', 'ripasso'):
            d[t][k] = [e for e in (frase(f, n, r) for n, r in B(f'{t}.{k}')) if e]
    P['parole'] = []
    for n, r in B('pa.elenco'):
        c = [x.strip() for x in r.split(' | ')]
        if len(c) != 4 or c[2] not in TIPI: avviso(f, n, f'parola | inglese | tipo | nota: {r[:50]}'); continue
        P['parole'].append({'it': c[0], 'en': c[1], 't': c[2], 'n': c[3]})
    P['testo'], nuovo = [], True
    for n, r in blocchi.get('pa.testo', []):
        if not r.strip(): nuovo = True; continue
        # «@Nome: battuta» in un dialogo, «= titoletto», «- voce di un elenco»
        m = re.match(r'@([^:]+):\s+(.+)$|([=-])\s+(.+)$', r); tipo = None
        if m: tipo, r, nuovo = m.group(1) or m.group(3), m.group(2) or m.group(4), True
        it, sep, en = r.partition(' || ')
        if not sep: avviso(f, n, 'manca la traduzione dopo ||')
        P['testo'].append([it.strip(), en.strip(), 1 if nuovo else 0, *([tipo] if tipo else [])]); nuovo = tipo in ('=', '-')
    P['scelte'] = [e for e in (scelta(f, n, r) for n, r in B('pa.scelte')) if e]
    return d

def tappe():
    L = []
    for r in open(os.path.join(SRC, 'tappe.txt'), encoding='utf-8'):
        m = re.match(r'(\d+)-(\d+) \| (.+?) \| (.+)$', r.strip())
        if m: L.append({'da': int(m.group(1)), 'a': int(m.group(2)), 't': m.group(3), 's': m.group(4)})
    return L

def senza_articolo(w): return re.sub(r"^((il|lo|la|i|gli|le) |l')", '', w)
def nudo(s): return re.sub(r'\*([^*=]+)(?:=[^*]+)?\*', r'\1', s)
def piena(e): return re.sub(r"' (?=\w)", "'", e['q'].replace('___', e['r'][0] if 'r' in e else e['ok']))

def controlla(giorni):
    ids, parole, per = {}, {}, {d['g']: d for d in giorni}
    if [d['g'] for d in giorni] != list(range(1, len(giorni) + 1)): avviso('giorni', 0, 'i giorni non sono in fila')
    for d in giorni:
        f, G, P = f"g{d['g']:03d}", d['gr'], d['pa']
        if not G['regola']: avviso(f, 0, 'manca la regola')
        if not os.path.exists(os.path.join(ROOT, 'img', 'luoghi', d.get('img', '?') + '.webp')): avviso(f, 0, f"immagine «{d.get('img')}» inesistente")
        for k, m in MINIMO.items():
            t, s = k.split('.')
            if len(d[t][s]) < m: avviso(f, 0, f'{k}: {len(d[t][s])} invece di almeno {m}')
        if not 10 <= len(P['parole']) <= 12: avviso(f, 0, f"{len(P['parole'])} parole nuove: devono essere 10–12")
        nomi = {p['it'] for p in P['parole']}
        for p in P['parole']:
            if norm(p['it']) in parole: avviso(f, 0, f"«{p['it']}» è già nel giorno {parole[norm(p['it'])]}")
            parole[norm(p['it'])] = d['g']
        for r in P['testo']:
            for seg in re.findall(r'\*([^*]+)\*', r[0]):
                w = seg.split('=')[-1]
                if not any(w == x or w == senza_articolo(x) for x in nomi): avviso(f, 0, f'testo: «{w}» non è una parola del giorno')
        nel = {senza_articolo(s.split('=')[-1]) for r in P['testo'] for s in re.findall(r'\*([^*]+)\*', r[0])}
        for w in nomi:
            if senza_articolo(w) not in nel: avviso(f, 0, f'«{w}» non compare nel testo')
            if not any(e['p'] == w for e in P['frasi']): avviso(f, 0, f'«{w}» non ha una frase da completare')
            if sum(e['p'] == w for e in P['riserva']) < 2: avviso(f, 0, f'«{w}» ha meno di due frasi di riserva')
        for t in ('gr', 'pa'):
            noti = set(G['punti']) if t == 'gr' else nomi
            for k in ('frasi', 'riserva', 'scelte', 'ripasso'):
                for e in d[t].get(k, []):
                    if k == 'ripasso':
                        g, _, p = e['p'].partition('.'); prima = per.get(int(g)) if g.isdigit() else None
                        if not prima or int(g) >= d['g'] or p not in (prima['gr']['punti'] if t == 'gr' else {x['it'] for x in prima['pa']['parole']}): avviso(f, 0, f"ripasso: «{e['p']}» non esiste")
                    elif e['p'] not in noti: avviso(f, 0, f"«{e['p']}» non è {'un punto' if t == 'gr' else 'una parola'} del giorno")
                    chiave = norm(piena(e))
                    if chiave in ids: avviso(f, 0, f'frase ripetuta: {piena(e)}')
                    ids[chiave] = 1
            for p in G['punti'] if t == 'gr' else []:
                if sum(e['p'] == p for e in G['riserva']) < 2: avviso(f, 0, f'il punto «{p}» ha meno di due frasi di riserva')
    tutti = [e['id'] for d in giorni for t in ('gr', 'pa') for k in ('frasi', 'riserva', 'scelte', 'ripasso') for e in d[t].get(k, [])]
    if len(tutti) != len(set(tutti)): avviso('giorni', 0, 'due frasi con lo stesso id')

def ortografia(giorni):
    ok = {x.split('#')[0].strip().lower() for x in open(os.path.join(ROOT, 'corso', 'parole_ok.txt'), encoding='utf-8')}
    it, en = {}, {}
    for d in giorni:
        f, G, P = f"g{d['g']:03d}", d['gr'], d['pa']
        T = [G['titolo'], P['titolo'], P['testoTitolo'], *(nudo(r[0]) for r in P['testo']), *(p['it'] for p in P['parole'])]
        note = [*G['regola'], *G['punti'].values(), *(p['n'] for p in P['parole'])]
        for t in (G, P):
            for k in ('frasi', 'riserva', 'ripasso', 'scelte'):
                for e in t.get(k, []):
                    T += [piena(e), *e.get('r', []), *e.get('a', []), *e.get('no', [])]; note.append(e.get('n', ''))
                    if t is P and 's' in e: en.setdefault(e['s'], f)
        # nelle note le parole straniere stanno fra «»
        T += [re.sub(r'«[^»]*»|~~.*?~~|\*\*-\w+\*\*|\*-\w+\*', ' ', re.sub(r'\*\*-\w+\*\*|\*-\w+\*', ' ', x)).replace('*', '') for x in note]
        T = [re.sub(r'(?<!\w)-\w+', '', s) for s in T]                     # le finali: -co, -zione
        for s in T:
            for rx, msg in ACCENTI:
                m = re.search(rx, s)
                if m and not (msg == 'due spazi' and s not in T[:40]): avviso(f, 0, f'{msg}: …{s[max(0, m.start()-20):m.end()+20]}…')
            for tk in TOKEN.findall(s):
                pz = [p for p in tk.split("'") if p]
                for i, p in enumerate(pz):
                    if not ((i < len(pz) - 1 or tk.endswith("'")) and p.lower() in ELISE): it.setdefault(p, f)
        for x in [r[1] for r in P['testo']] + [p['en'] for p in P['parole']]: en.setdefault(x, f)
    dubbie = hunspell(list(it), 'it_IT'); liscia = lambda w: w.translate(str.maketrans('àèéìòóù', 'aeeioou'))
    storte = hunspell([liscia(w) for w in dubbie], 'it_IT')              # «mèdico»: l'accento scritto per far capire dove cade
    for w in sorted(w for w in dubbie if liscia(w) in storte or not re.search('[àèéìòóù].', w)):
        if w.lower() not in ok and not w[0].isupper(): avviso(it[w], 0, f'«{w}» non è nel dizionario italiano')
    pe = {}
    for s, f in en.items():
        for tk in TOKEN.findall(s.replace('’', "'")): pe.setdefault(tk.strip("'"), f)
    for w in sorted(hunspell(list(pe), 'en_GB') - {'ragù', 'Sportello', 'Amico', 'dente', 'passata', 'deglaze', 'ladyfingers', 'mascarpone', 'moka', 'Veneto', 'Betta', 'Pasquale', 'Bice', 'Isotta', 'Raffaella', 'Carrà', 'Ancona', 'Como', 'Cremona', 'Murano', 'Uuh', 'granita', 'LUCA', 'Luca', 'VIXI', 'regift', 'regifted', 'th', 'voi', 'sidewalk', 'Bassi', 'Conti', 'rd', 'Alghero', 'Efisio', 'Meli', 'Molise', 'Rosalba', 'tellings', 'Giada', 'Nunzio', 'Pavone', 'Remo', 'gerundio', 'newsstand', 'newsstands', 'Rovigo', 'Yusuf', 'Befana', 'Cortina', 'Marisa', 'Nando', 'panettone', 'Fulvio', 'Livia', 'Morandin', "Morandin's", 'Bolzano', 'Matera', 'Borgo', 'Secco', 'Olmi', 'Tosi', 'noi', 'io', 'Aldo', 'Battista', 'Ferri', 'Giorgini', 'Pitti', 'Sala', 'Calabria', 'Monviso', 'Ornella', 'arancino', 'passato', 'prossimo', 'Modena', 'Pilar', 'Soderini', 'Vasari', 'lui', 'satnav', 'schoolbag', 'Fausto', 'Teodoro', "Teodoro's", 'participio', 'remoto', 'Istat', 'Morterone', 'futuro', 'il', 'imperfetto', 'magari', 'passivo'}): avviso(pe[w], 0, f'«{w}» non è nel dizionario inglese')

def main():
    giorni = sorted((d for d in map(leggi, glob.glob(os.path.join(SRC, 'g[0-9]*.txt'))) if d), key=lambda d: d['g'])
    controlla(giorni); ortografia(giorni)
    T = tappe()
    corpo = {'meta': {'aggiornato': datetime.date.today().isoformat(), 'giorni': len(giorni), 'previsti': T[-1]['a'], 'tappe': T}, 'giorni': giorni}
    if os.path.exists(OUT):                                 # se non è cambiato niente resta anche la data
        prima = json.load(open(OUT, encoding='utf-8'))
        if prima.get('giorni') == giorni and prima['meta'].get('tappe') == T: corpo['meta'] = prima['meta']
    with open(OUT, 'w', encoding='utf-8') as h: json.dump(corpo, h, ensure_ascii=False, separators=(',', ':'))
    for d in giorni:
        G, P = d['gr'], d['pa']; c = lambda t: ' + '.join(str(len(t[k])) for k in ('frasi', 'ripasso', 'riserva'))
        print(f"Giorno {d['g']}: grammatica {c(G)} · parole {len(P['parole'])}, testo {sum(len(nudo(r[0]).split()) for r in P['testo'])} parole, scelte {len(P['scelte'])}, frasi {c(P)}")
    print('\n'.join(avvisi) if avvisi else 'Nessun avviso.')
    print(f'giorni.json: {os.path.getsize(OUT) // 1024} KB')
if __name__ == '__main__': main()

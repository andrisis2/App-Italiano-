#!/usr/bin/env python3
"""Costruisce corso.json («Un anno in Italia», il corso in 365 giorni) dai sorgenti in corso/.

    python3 tools/build_corso.py            costruisce corso.json e stampa avvisi e resoconto
    python3 tools/build_corso.py --solo 12  avvisi solo per la settimana 12 (il file si costruisce comunque tutto)
    python3 tools/build_corso.py --nomi     stampa anche i nomi propri che il dizionario non conosce

I sorgenti: corso/moduli.txt, corso/s01.txt … s52.txt (una settimana per file, formato in
corso/FORMATO.md), corso/regioni.txt (le schede delle venti regioni) e corso/parole_ok.txt
(parole giuste che il dizionario non conosce).

Controlli: sezioni mancanti, parole introdotte due volte, parole del giorno che non compaiono
nella storia, opzioni ripetute, esercizi incompleti, accenti e apostrofi sbagliati e, se c'è
hunspell (apt install hunspell hunspell-it hunspell-en-gb), l'ortografia di italiano e inglese.
Senza hunspell il corso si costruisce lo stesso, solo senza quel controllo.
"""
import datetime, functools, json, os, re, shutil, subprocess, sys, unicodedata
from collections import OrderedDict, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'corso')
OUT = os.path.join(ROOT, 'corso.json')
TIPI = {'m', 'f', 'mf', 'mp', 'fp', 'v', 'agg', 'avv', 'cong', 'prep', 'pron', 'espr', 'inter', 'nome'}
VUOTE = set('a al alla allo ai agli alle di del della dello dei degli delle da dal dalla in nel nella nei con su sul sulla per tra fra il lo la i gli le un uno una e o si che non qualcosa qualcuno qc qn essere avere fare dare ci ne se'.split())

avvisi = []
def avviso(f, n, msg): avvisi.append((os.path.basename(f) if f else '', n, msg))

# ---------- utilità ----------
def hash36(s):                                   # la stessa di hashStr nell'app (djb2, base 36)
    h = 5381
    for ch in s: h = ((h << 5) + h + ord(ch)) & 0xFFFFFFFF
    out, digits = '', '0123456789abcdefghijklmnopqrstuvwxyz'
    while True:
        h, r = divmod(h, 36); out = digits[r] + out
        if not h: return out

def senza_segni(s): return re.sub(r'\*([^*|]+)(?:\|[^*]+)?\*', r'\1', s)
def senza_accenti(s): return ''.join(c for c in unicodedata.normalize('NFD', s) if unicodedata.category(c) != 'Mn')
def norm(s):
    s = re.sub(r"[^\w\s']", ' ', senza_segni(s).lower().replace('’', "'"))
    return re.sub(r'\s+', ' ', s).strip()
def chiave_parola(s):                            # senza articolo, per confrontare con il dizionario
    return re.sub(r"^(il|lo|la|i|gli|le|un|uno|una|l'|un')\s*", '', norm(s)).strip()
def gettoni(s): return [t for t in re.split(r"[\s']+", norm(s)) if t]
def radice(w):
    w = senza_accenti(w)
    w = re.sub(r'(arsi|ersi|irsi|rsi)$', lambda m: m.group(1)[:-2], w)
    return w[:max(3, len(w) - 3)] if len(w) > 5 else w[:3] if len(w) > 3 else w
@functools.lru_cache(None)
def radici(parola): return tuple(radice(g) for g in ([g for g in gettoni(parola) if g not in VUOTE] or gettoni(parola)))
@functools.lru_cache(256)
def inizi(testo):                                # tutti gli inizi di parola del testo: «t comincia con r» diventa «r in inizi»
    return frozenset(t[:i] for t in map(senza_accenti, gettoni(testo)) for i in range(1, len(t) + 1))
def contiene(parola, testo):
    """Vero se le parole piene di «parola» compaiono (in qualunque forma) nel testo."""
    return inizi(testo).issuperset(radici(parola))
def qualcuna(parola, testo): return not inizi(testo).isdisjoint(radici(parola))

# ---------- lettura ----------
def taglia_nota(s):
    if ' // ' in s:
        a, b = s.split(' // ', 1); return a.strip(), b.strip()
    return s.strip(), ''
def due(s, sep=' = '):
    if sep not in s: return s.strip(), ''
    a, b = s.rsplit(sep, 1); return a.strip(), b.strip()

def leggi_opzioni(f, n, s):
    m = re.search(r'\{(.+)\}', s)
    if not m: avviso(f, n, 'mancano le opzioni {giusta | sbagliata}'); return s.strip(), '', []
    op = [x.strip() for x in m.group(1).split('|')]
    if len(op) < 3: avviso(f, n, f'solo {len(op)} opzioni')
    if len({x.lower() for x in op}) != len(op): avviso(f, n, f'opzioni ripetute: {op}')
    if any(not x for x in op): avviso(f, n, 'opzione vuota')
    return (s[:m.start()] + s[m.end():]).strip(), op[0], op[1:]

def domanda(f, n, riga, pref='ce'):
    corpo, nota = taglia_nota(riga); corpo, en = due(corpo)
    q, ok, op = leggi_opzioni(f, n, corpo)
    if '___' in q and not en and pref == 'ce': avviso(f, n, 'manca la traduzione')
    if '___' not in q and not q.rstrip().endswith(('?', ':', '…')): avviso(f, n, f'né spazio ___ né domanda: {q[:50]}')
    e = OrderedDict(t='s', id=pref + hash36(q + '|' + ok), q=q, ok=ok, opts=op)
    if en: e['en'] = en
    if nota: e['nota'] = nota
    return e

def esercizio(f, n, r):
    segno, r = r[0], r[1:].strip()
    if segno == '?': return domanda(f, n, r)
    corpo, nota = taglia_nota(r)
    if segno == '&':
        coppie = []
        for c in corpo.split(' | '):
            a, b = due(c)
            if not b: avviso(f, n, f'coppia senza =: {c}')
            coppie.append([a, b])
        if len(coppie) < 4: avviso(f, n, 'meno di 4 coppie')
        if len({b.lower() for _, b in coppie}) != len(coppie) or len({a.lower() for a, _ in coppie}) != len(coppie): avviso(f, n, 'coppie ripetute')
        e = OrderedDict(t='m', id='ce' + hash36('&' + corpo), c=coppie)
        if nota: e['nota'] = nota
        return e
    corpo, en = due(corpo)
    if not en: avviso(f, n, 'manca la traduzione')
    if segno == '>':
        if '→' not in corpo: avviso(f, n, 'manca →'); return None
        q, a = [x.strip() for x in corpo.rsplit('→', 1)]   # nella consegna ci può essere un'altra →
        ok = [x.strip() for x in a.split(' / ') if x.strip()]
        if not ok: avviso(f, n, 'manca la risposta')
        if any('→' in x or '___' in x for x in ok): avviso(f, n, f'due → nella stessa riga: {a[:40]}')
        if q.count('___') > 1: avviso(f, n, 'più di uno spazio ___')
        e = OrderedDict(t='w', id='ce' + hash36(q + '|' + (ok[0] if ok else '')), q=q, ok=ok)
    elif segno == '~':
        np = len(corpo.split())
        if not 3 <= np <= 14: avviso(f, n, f'frase da comporre di {np} parole')
        e = OrderedDict(t='c', id='ce' + hash36('~' + corpo), it=corpo)
    elif segno == '@':
        if '→' not in corpo: avviso(f, n, 'manca →'); return None
        frase, q = [x.strip() for x in corpo.split('→', 1)]
        q, ok, op = leggi_opzioni(f, n, q)
        e = OrderedDict(t='a', id='ce' + hash36('@' + frase), it=frase, q=q, ok=ok, opts=op)
    elif segno == '!':
        if '→' not in corpo or ' > ' not in corpo.split('→', 1)[1]: avviso(f, n, 'manca → sbagliato > giusto'); return None
        frase, c = [x.strip() for x in corpo.split('→', 1)]
        ko, ok = [x.strip() for x in c.split(' > ', 1)]
        volte = len(re.findall(r'(?<!\w)' + re.escape(ko) + r'(?!\w)', frase))
        if volte != 1: avviso(f, n, f'«{ko}» non è nella frase' if not volte else f'«{ko}» è nella frase {volte} volte')
        if ko == ok: avviso(f, n, 'errore e correzione uguali')
        e = OrderedDict(t='e', id='ce' + hash36('!' + frase), q=frase, ko=ko, ok=[x.strip() for x in ok.split(' / ')])
    else: avviso(f, n, f'riga non capita: {segno}{r[:40]}'); return None
    if en: e['en'] = en
    if nota: e['nota'] = nota
    return e

def parola(f, n, r):
    m = re.search(r'\s*\[([^\]]*)\]\s*$', r); t, nota = '', ''
    if m:
        pezzi = [x.strip() for x in m.group(1).split(';')]; t = pezzi[0]; nota = '; '.join(p for p in pezzi[1:] if p); r = r[:m.start()]
        if t not in TIPI: avviso(f, n, f'tipo sconosciuto «{t}»')
    else: avviso(f, n, 'manca il tipo [v], [espr]…')
    it, en = due(r)
    if not en: avviso(f, n, f'parola senza traduzione: {it}')
    p = OrderedDict(it=it, en=en, t=t)
    if nota: p['nota'] = nota
    return p

def da_costruire(f, n, r):
    corpo, nota = taglia_nota(r); its, en = due(corpo)
    if not en: avviso(f, n, 'frase da costruire senza inglese')
    alt = [x.strip() for x in its.split(' | ')]
    t = OrderedDict(id='ct' + hash36(alt[0]), it=alt[0], en=en)
    if len(alt) > 1: t['alt'] = alt[1:]
    if nota: t['nota'] = nota
    return t

def leggi_storia(f, righe):
    """righe = [(numero, testo)] → frasi [it, en, (1 se comincia un capoverso)], domande"""
    frasi, dom, capo = [], [], False
    for n, r in righe:
        if not r.strip(): capo = bool(frasi); continue
        if r.startswith('?'): dom.append(domanda(f, n, r[1:].strip(), 'cq')); continue
        it, en = due(r)
        if not en: avviso(f, n, f'frase senza traduzione: {r[:50]}')
        frasi.append([it, en, 1] if capo else [it, en]); capo = False
    return frasi, dom

def leggi_settimana(f):
    righe = open(f, encoding='utf-8').read().split('\n')
    m = re.match(r'#\s*Settimana\s+(\d+)\s*\|(.+)', righe[0])
    if not m: avviso(f, 1, 'testata non capita'); return None, []
    camp = [x.strip() for x in m.group(2).split('|')]
    sett = OrderedDict(n=int(m.group(1)), modulo=(int(m.group(1)) - 1) // 4 + 1, titolo=camp[0], sub=camp[1] if len(camp) > 1 else '', reg=camp[2] if len(camp) > 2 else '')
    giorni, cur, sez = [], None, None
    for n, r in enumerate(righe[1:], 2):
        r = r.rstrip()
        m = re.match(r'##\s+(\d+)\s*\|\s*(.+)', r)
        if m and not r.startswith('###'):
            pezzi = [x.strip() for x in m.group(2).split('|')]
            cur = dict(g=int(m.group(1)), titolo=pezzi[0], lingua=pezzi[1] if len(pezzi) > 1 else '', campi=defaultdict(list), sez=OrderedDict(), riga=n)
            giorni.append(cur); sez = None; continue
        m = re.match(r'###\s+(.+)', r)
        if m:
            pezzi = [x.strip() for x in m.group(1).split('|')]
            sez = pezzi[0].lower(); cur['sez'][sez] = dict(titoli=pezzi[1:], righe=[], n=n); continue
        if cur is None:
            if r.strip(): avviso(f, n, 'riga fuori da un giorno')
            continue
        if sez is None:
            m = re.match(r'(img|goal|breve|vedi|parla|reg|ok)\s*:\s*(.*)', r)
            if m: cur['campi'][m.group(1)].append(m.group(2).strip())
            elif r.strip(): avviso(f, n, f'campo non capito: {r[:50]}')
            continue
        cur['sez'][sez]['righe'].append((n, r))
    return sett, [componi(f, sett, g) for g in giorni]

SEGNI = '?>~@!&'
OK_GIORNO = {}                                  # «ok:» parole ammesse solo quel giorno (dialetto, gergo, lingue straniere)
def componi(f, sett, g):
    n = g['g']; c = g['campi']; s = g['sez']
    d = OrderedDict(g=n, s=sett['n'])
    esame = n == 365; rip = not esame and n % 7 == 0
    d['tipo'] = 'esame' if esame else 'test' if n % 28 == 0 else 'ripasso' if rip else 'lezione'
    if not esame and (n - 1) // 7 + 1 != sett['n']: avviso(f, g['riga'], f'il giorno {n} non è della settimana {sett["n"]}')
    d['titolo'] = g['titolo']
    if g['lingua']: d['lingua'] = g['lingua']
    for k in ('img', 'goal', 'parla', 'reg'):
        if c[k]: d[k] = c[k][0]
    if c['breve']: d['breve'] = c['breve']
    if c['ok']: OK_GIORNO[n] = {x.lower() for x in re.split(r"[\s,']+", ' '.join(c['ok'])) if x}
    if c['vedi']: d['vedi'] = [x.strip() for x in ','.join(c['vedi']).split(',') if x.strip()]
    pieno = lambda x: [(i, r.strip()) for i, r in s[x]['righe'] if r.strip()] if x in s else []
    if 'storia' in s: d['storia'], d['domande'] = leggi_storia(f, s['storia']['righe'])
    if 'romanzo' in s:
        t = s['romanzo']['titoli'] + ['', '', '']
        d['ep'] = OrderedDict(n=int(t[0] or 0), titolo=t[1], dove=t[2])
        d['storia'], d['domande'] = leggi_storia(f, s['romanzo']['righe'])
    if 'lingua' in s:
        d['lezione'] = '\n'.join(r for _, r in s['lingua']['righe']).strip()
        if sett['n'] >= 25: d['lit'] = 1
    if 'parole' in s: d['parole'] = [parola(f, i, r) for i, r in pieno('parole')]
    if 'esercizi' in s:
        d['esercizi'] = []
        for i, r in pieno('esercizi'):
            if r[0] not in SEGNI: avviso(f, i, f'esercizio senza segno: {r[:40]}'); continue
            e = esercizio(f, i, r)
            if e: d['esercizi'].append(e)
    if 'costruisci' in s: d['costruisci'] = [da_costruire(f, i, r) for i, r in pieno('costruisci')]
    if 'tocca a te' in s:
        t = OrderedDict(titolo=(s['tocca a te']['titoli'] or [''])[0], it='', en='', check=[], modello=''); ult = None
        for i, r in s['tocca a te']['righe']:
            m = re.match(r'(it|en|modello)\s*:\s*(.*)', r)
            if m: ult = m.group(1); t[ult] = m.group(2).strip()
            elif r.startswith('- '): t['check'].append(r[2:].strip()); ult = None
            elif r.strip() and ult: t[ult] += '\n' + r.strip()
            elif r.strip(): avviso(f, i, f'riga non capita in Tocca a te: {r[:40]}')
        for k in ('it', 'en', 'modello'):
            if not t[k]: avviso(f, s['tocca a te']['n'], f'Tocca a te: manca «{k}»')
        if len(t['check']) < 3: avviso(f, s['tocca a te']['n'], 'Tocca a te: meno di 3 punti')
        d['tocca'] = t
    controlla_giorno(f, g['riga'], d)
    return d

def n_parole(d): return sum(len(senza_segni(x[0]).split()) for x in d.get('storia', []))
def controlla_giorno(f, n, d):
    t = d['tipo']
    if t == 'lezione':
        for k in ('lingua', 'img', 'goal', 'breve', 'storia', 'lezione', 'parole', 'esercizi', 'costruisci', 'parla'):
            if not d.get(k): avviso(f, n, f'giorno {d["g"]}: manca «{k}»')
        np = n_parole(d)
        if not 95 <= np <= 200: avviso(f, n, f'giorno {d["g"]}: storia di {np} parole')
        if not 6 <= len(d.get('parole', [])) <= 9: avviso(f, n, f'giorno {d["g"]}: {len(d.get("parole", []))} parole nuove')
        if len(d.get('esercizi', [])) < 9: avviso(f, n, f'giorno {d["g"]}: {len(d.get("esercizi", []))} esercizi')
        if len(d.get('costruisci', [])) < 6: avviso(f, n, f'giorno {d["g"]}: {len(d.get("costruisci", []))} frasi da costruire')
        if len(d.get('domande', [])) < 2: avviso(f, n, f'giorno {d["g"]}: meno di 2 domande sulla storia')
        # le parole del giorno, nella storia, sono fra asterischi
        segnate = [m.group(1) + ('|' + m.group(2) if m.group(2) else '') for x in d.get('storia', []) for m in re.finditer(r'\*([^*|]+)(?:\|([^*]+))?\*', x[0])]
        trovate = set()
        for sg in segnate:
            forma, _, lemma = sg.partition('|'); voce = None
            for k, p in enumerate(d.get('parole', [])):
                if (lemma and norm(lemma) == norm(p['it'])) or (not lemma and contiene(p['it'], forma)): voce = k; break
            if voce is None and not lemma:
                for k, p in enumerate(d.get('parole', [])):
                    if k not in trovate and qualcuna(p['it'], forma): voce = k; break
            if voce is None: avviso(f, n, f'giorno {d["g"]}: «{sg}» nella storia non è fra le parole del giorno'); continue
            trovate.add(voce); d['parole'][voce].setdefault('f', forma)
        for k, p in enumerate(d.get('parole', [])):
            if k not in trovate: avviso(f, n, f'giorno {d["g"]}: la parola «{p["it"]}» non è segnata nella storia')
        for x in d.get('storia', []): x[0] = re.sub(r'\*([^*|]+)\|[^*]+\*', r'*\1*', x[0])
    elif t in ('ripasso', 'test'):
        for k in ('ep', 'storia', 'domande', 'costruisci', 'tocca'):
            if not d.get(k): avviso(f, n, f'giorno {d["g"]}: manca «{k}»')
        np = n_parole(d)
        if not 170 <= np <= 330: avviso(f, n, f'giorno {d["g"]}: episodio di {np} parole')
        if d.get('ep') and d['ep']['n'] != d['s']: avviso(f, n, f'giorno {d["g"]}: episodio {d["ep"]["n"]} nella settimana {d["s"]}')
        nm = len(d.get('tocca', {}).get('modello', '').split())
        if not 60 <= nm <= 220: avviso(f, n, f'giorno {d["g"]}: modello di {nm} parole')
    img = d.get('img')
    if img and not os.path.exists(os.path.join(ROOT, 'img', 'luoghi', img + '.webp')): avviso(f, n, f'giorno {d["g"]}: manca l\'illustrazione «{img}»')

# ---------- le schede delle regioni ----------
REGIONI = 'piemonte vda liguria lombardia trentino veneto fvg emilia toscana umbria marche lazio abruzzo molise campania puglia basilicata calabria sicilia sardegna'.split()
MACRO = {'nord': REGIONI[:8], 'centro': REGIONI[8:13], 'sud': REGIONI[12:19]}
def leggi_regioni(f):
    """Una scheda per regione (com'è fatta: FORMATO.md, «Le schede delle regioni»)"""
    out, cur, vuota = [], None, True
    if not os.path.exists(f): return out
    def tre(r, n):                                      # «nome | italiano = inglese ~ regioni per cui andrebbe bene lo stesso»
        r, _, anche = r.partition(' ~ ')
        nome, _, resto = r.partition('|'); a, b = due(resto)
        if not (nome.strip() and a and b): avviso(f, n, f'manca un pezzo: {r[:50]}')
        anche = [y for x in re.split(r'[,\s]+', anche.strip()) if x for y in MACRO.get(x, [x])]
        for x in anche:
            if x not in REGIONI: avviso(f, n, f'regione sconosciuta: {x}')
        return [nome.strip(), a, b] + ([sorted(set(anche) - {cur['id']})] if anche else [])
    for n, r in enumerate(open(f, encoding='utf-8').read().split('\n'), 1):
        r = r.rstrip()
        if not r: vuota = True; continue
        if r.startswith('# '): continue
        m = re.match(r'##\s+(\w+)\s*\|\s*(.+)', r)
        if m:
            cur = OrderedDict(id=m.group(1), testo=[], date=[], gente=[], tavola=[], parole=[]); cur['_n'] = n; out.append(cur)
            if cur['id'] not in REGIONI: avviso(f, n, f'regione sconosciuta: {cur["id"]}')
            continue
        if cur is None: avviso(f, n, 'riga fuori da una regione'); continue
        m = re.match(r'(capoluogo|abitanti|ill|motto|ok)\s*:\s*(.*)', r)
        if m:
            k, v = m.group(1), m.group(2).strip()
            if k == 'motto':
                nome, a, b = tre(v, n)[:3]; v = [nome, b, a]
            cur[k] = v
        elif r.startswith('- '):
            a, b = due(r[2:])
            if not (a and b): avviso(f, n, f'manca la traduzione: {r[:50]}')
            cur['testo'].append([a, b, 1] if vuota else [a, b]); vuota = False
        elif r[:2] in ('* ', '@ ', '% ', '" '): cur[{'*': 'date', '@': 'gente', '%': 'tavola', '"': 'parole'}[r[0]]].append(tre(r[2:], n))
        else: avviso(f, n, f'riga non capita: {r[:50]}')
    for c in out:
        n = c.pop('_n'); np = sum(len(t[0].split()) for t in c['testo'])
        for k in ('capoluogo', 'abitanti', 'motto'):
            if not c.get(k): avviso(f, n, f'{c["id"]}: manca «{k}»')
        if not 130 <= np <= 280: avviso(f, n, f'{c["id"]}: testo di {np} parole')
        for k, a, b in (('date', 5, 8), ('gente', 4, 6), ('tavola', 3, 5), ('parole', 3, 5)):
            if not a <= len(c[k]) <= b: avviso(f, n, f'{c["id"]}: {len(c[k])} righe di «{k}»')
        ill = c.get('ill')
        if ill and not os.path.exists(os.path.join(ROOT, 'img', 'luoghi', ill + '.webp')): avviso(f, n, f'{c["id"]}: manca l\'illustrazione «{ill}»')
        c['_righe'] = n
    for k in REGIONI:
        if k not in [c['id'] for c in out]: avviso(f, 1, f'manca la regione «{k}»')
    return out

# ---------- ortografia ----------
TOKEN = re.compile(r"[A-Za-zÀ-ÖØ-öø-ÿ]+(?:['’][A-Za-zÀ-ÖØ-öø-ÿ]+)*['’]?")
ELISE = set("l un dell all dall nell sull coll d c n s m t v quest quell sant grand bell com dov cos quant anch senz mezz nient quand tutt pover buon trent vent cinquant mill quarant sessant settant ottant novant cent dov sott dopodoman anch pur nemmen neanch mo po va fa sta di".split())
def hunspell(parole, dic):
    if not shutil.which('hunspell') or not parole: return set()
    p = subprocess.run(['hunspell', '-d', dic, '-i', 'utf-8', '-l'], input='\n'.join(parole), capture_output=True, text=True, encoding='utf-8')
    return {x.strip() for x in p.stdout.split('\n') if x.strip()} if p.returncode == 0 else set()
def testi(d):
    """(italiano, inglese) di un giorno"""
    it, en = [d['titolo'], d.get('parla', '')], [d.get('goal', '')]
    for x in d.get('storia', []): it.append(senza_segni(x[0])); en.append(x[1])
    for e in d.get('esercizi', []) + d.get('domande', []):
        t = e['t']
        if t == 'm': it += [a for a, _ in e['c']]; continue                     # a destra può esserci inglese o italiano
        if t in 'sw': it.append(e['q'])
        if t in 'ca': it.append(e['it'])
        if t == 'a': it.append(e['q'])
        if t == 'e': it += [re.sub(r' {2,}', ' ', re.sub(r'(?<!\w)' + re.escape(e['ko']) + r'(?!\w)', '', e['q'])), *e['ok']]
        elif 'ok' in e: it += [e['ok']] if isinstance(e['ok'], str) else e['ok']
        en.append(e.get('en', ''))
    for p in d.get('parole', []): it.append(p['it']); en.append(p['en'])
    for t in d.get('costruisci', []): it += [t['it'], *t.get('alt', [])]; en.append(t['en'])
    if d.get('tocca'): it += [d['tocca']['it'], d['tocca']['modello']]; en += [d['tocca']['en'], *d['tocca']['check']]
    if d.get('lit'): it += [senza_markdown(r) for r in (d.get('lezione', '') + '\n' + testo_breve(d)).split('\n')]
    return it, en
def senza_markdown(r):
    """una riga di lezione senza segni: «dim**mi**» torna una parola sola, le frasi ~~sbagliate~~ si saltano"""
    r = re.sub(r'~~.*?~~', ' ', r).replace('*', '')
    return re.sub(r' {2,}', ' ', re.sub(r'[|#>]', ' ', r)).strip()
def testo_breve(d):
    b = d.get('breve', '')
    return b if isinstance(b, str) else '\n'.join(b)

ACCENTI = [(r"\bperchè\b|\bpoichè\b|\bfinchè\b|\bbenchè\b|\banzichè\b|\bnè\b|\bsè\b(?!\sstess)|\baffinchè\b|\bcosicchè\b", 'accento: é, non è'), (r"\bE'", "È, non E'"), (r"\bpò\b", "po'"), (r"qual'è", 'qual è'), (r"\bun'(altro|amico|uomo|anno|italiano)\b", 'un senza apostrofo'), (r"[‘’]", "apostrofo dritto"), (r"[“”]", 'virgolette «»'), (r"\bpiu\b|\bgia\b|\bcosi\b|\bcitta\b|\bcioe\b|\bpuo\b", 'manca un accento'), (r"  +", 'due spazi')]
# i pezzi di parola delle lezioni («-zione», «ri-») non sono parole da cercare nel dizionario
AFFISSI = re.compile(r"(?<![\w-])\**-[^\W\d_]+|\b[^\W\d_]+-(?!\w)")
def controlla_testi(voci):
    """voci: (file, riga, etichetta, testi italiani, testi inglesi, parole ammesse)"""
    ok = set()
    fn = os.path.join(SRC, 'parole_ok.txt')
    if os.path.exists(fn): ok = {x.split('#')[0].strip().lower() for x in open(fn, encoding='utf-8') if x.split('#')[0].strip()}
    dove_it, dove_en, nomi = {}, {}, {}
    for v in voci:
        f, n, tag, it, en, suoi = v
        for s in it:
            for rx, msg in ACCENTI:
                m = re.search(rx, s)
                if m and m.group(0).lower() not in suoi: avviso(f, n, f'{tag}: {msg}: …{s[max(0, m.start() - 20):m.end() + 20]}…')
            for tk in TOKEN.findall(AFFISSI.sub(' ', s.replace('’', "'"))):
                pezzi = [p for p in tk.split("'") if p]
                for i, p in enumerate(pezzi):
                    if (i < len(pezzi) - 1 or tk.endswith("'")) and p.lower() in ELISE or p.lower() in suoi: continue
                    dove_it.setdefault(p, v)
        for s in en:
            for tk in TOKEN.findall(AFFISSI.sub(' ', s.replace('’', "'"))):
                if tk.strip("'").lower() not in suoi: dove_en.setdefault(tk.strip("'"), v)
    for w in sorted(hunspell(list(dove_it), 'it_IT')):
        f, n, tag = dove_it[w][:3]
        if w.lower() in ok: continue
        if w[0].isupper(): nomi[w] = tag; continue
        avviso(f, n, f'{tag}: «{w}» non è nel dizionario italiano')
    ignote = hunspell(list(dove_en), 'en_GB')
    ignote &= hunspell(sorted(ignote), 'it_IT')            # negli obiettivi in inglese ci sono parole italiane
    for w in sorted(ignote):
        f, n, tag = dove_en[w][:3]
        if w.lower() in ok or w[0].isupper() or w.lower() in {x.lower() for x in dove_it}: continue
        avviso(f, n, f'{tag}: «{w}» non è nel dizionario inglese')
    return nomi

# ---------- costruzione ----------
def main():
    args = sys.argv[1:]
    solo = args[args.index('--solo') + 1] if '--solo' in args else ''          # una settimana, o «regioni»
    solo = '' if not solo else 'regioni.txt' if solo == 'regioni' else f's{int(solo):02d}.txt'
    moduli = []
    for r in open(os.path.join(SRC, 'moduli.txt'), encoding='utf-8'):
        if r.strip() and not r.startswith('#'):
            n, t, l, ill, dsc = [x.strip() for x in r.split('|')]
            moduli.append(OrderedDict(n=int(n), titolo=t, livello=l, ill=ill, desc=dsc))
    kn = json.load(open(os.path.join(ROOT, 'knowledge.json'), encoding='utf-8'))
    diz = {}
    for v in kn['dizionario']: diz.setdefault(chiave_parola(v['it']), v['id'])
    settimane, giorni, file_di = [], [], {}
    for k in range(1, 53):
        f = os.path.join(SRC, f's{k:02d}.txt')
        if not os.path.exists(f): continue
        s, gg = leggi_settimana(f)
        if not s: continue
        attesi = list(range((k - 1) * 7 + 1, k * 7 + 1)) + ([365] if k == 52 else [])
        if [d['g'] for d in gg] != attesi: avviso(f, 1, f'giorni {[d["g"] for d in gg]}, attesi {attesi}')
        settimane.append(s); giorni += gg
        for d in gg: file_di[d['g']] = f
    # id delle parole; una parola si introduce una volta sola
    viste, ids = {}, {}
    for d in giorni:
        for p in d.get('parole', []):
            k = chiave_parola(p['it'])
            if k in viste: avviso(file_di[d['g']], d['g'], f'giorno {d["g"]}: «{p["it"]}» già introdotta il giorno {viste[k]}')
            viste.setdefault(k, d['g'])
            p['id'] = diz.get(k) or 'c:' + senza_accenti(re.sub(r"[\s']+", '-', k)); p.move_to_end('id', last=False)
            if p['id'] in ids and ids[p['id']] != k: avviso(file_di[d['g']], d['g'], f'id doppio {p["id"]}')
            ids[p['id']] = k
        for lst in ('esercizi', 'domande', 'costruisci'):
            for e in d.get(lst, []):
                if e['id'] in ids: avviso(file_di[d['g']], d['g'], f'giorno {d["g"]}: esercizio ripetuto ({e.get("q") or e.get("it") or e["id"]})')
                ids[e['id']] = 1
    # i rimandi «vedi:» devono esistere
    dove = dict(gym='palestra', ref='riferimento', luogo='luoghi', dialogo='dialoghi', lettura='letture', cultura='cultura')
    for d in giorni:
        for v in d.get('vedi', []):
            k, _, i = v.partition(':')
            if k == 'verbo': buono = any(x['inf'] == i for x in kn['verbi'])
            else: buono = k in dove and any(x['id'] == i for x in kn[dove[k]])
            if not buono: avviso(file_di[d['g']], d['g'], f'giorno {d["g"]}: rimando che non esiste: {v}')
    # le parole-aiuto delle frasi da costruire
    intro = []
    for d in giorni:
        intro += d.get('parole', [])
        for t in d.get('costruisci', []):
            w = [p['id'] for p in intro if contiene(p['it'], t['it'])]
            if w: t['w'] = w[-4:]
    fr = os.path.join(SRC, 'regioni.txt'); regioni = leggi_regioni(fr)
    voci = [(file_di[d['g']], d['g'], f'giorno {d["g"]}', *testi(d), OK_GIORNO.get(d['g'], ())) for d in giorni]
    for c in regioni:                                       # i nomi dei piatti e le parole in dialetto non si controllano
        righe = c['testo'] + [x[1:] for k in ('date', 'gente', 'tavola', 'parole') for x in c[k]] + [[c['motto'][2], c['motto'][1]]]
        voci.append((fr, c.pop('_righe'), c['id'], [x[0] for x in righe], [x[1] for x in righe], set(c.pop('ok', '').lower().split())))
    nomi = controlla_testi([v for v in voci if not solo or os.path.basename(v[0]) == solo])
    corso = OrderedDict(versione=1, aggiornato=datetime.date.today().isoformat(), titolo='Un anno in Italia', moduli=moduli, settimane=settimane, giorni=giorni)
    if regioni: corso['regioni'] = regioni
    with open(OUT, 'w', encoding='utf-8') as fo: json.dump(corso, fo, ensure_ascii=False, separators=(',', ':'))
    for f, n, m in avvisi:
        if solo and f and f != solo: continue
        print(f'  {f}:{n}  {m}')
    if '--nomi' in args: print('nomi propri:', ', '.join(f'{w} ({g})' for w, g in sorted(nomi.items())))
    lez = [d for d in giorni if d['tipo'] == 'lezione']
    print(f'{len(giorni)} giorni ({len(lez)} lezioni) · {sum(len(d.get("parole", [])) for d in giorni)} parole · '
          f'{sum(len(d.get("esercizi", [])) + len(d.get("domande", [])) for d in giorni)} esercizi e domande · '
          f'{sum(len(d.get("costruisci", [])) for d in giorni)} frasi da costruire · '
          f'{sum(n_parole(d) for d in giorni)} parole di storie · {os.path.getsize(OUT) // 1024} KB · {len(avvisi)} avvisi')

if __name__ == '__main__': main()

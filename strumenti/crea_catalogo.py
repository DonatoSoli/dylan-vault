#!/usr/bin/env python3
"""Dylan Vault - genera catalogo.json dalle liste di Wikipedia (it) + copertine ComicsBox.
Si usa solo per rigenerare il catalogo storico. Solo libreria standard.
Uso: python crea_catalogo.py [cartella_con_wl.json_e_wf.json]"""
import json, re, sys, time, pathlib, urllib.request, urllib.error, html
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parent.parent
UA = {"User-Agent": "Mozilla/5.0 (compatible; collezione privata)"}
API = "https://it.wikipedia.org/w/api.php?action=parse&prop=wikitext&format=json&formatversion=2&page="

def wiki(page, local):
    if local and local.exists():
        raw = local.read_text("utf-8")
    else:
        raw = urllib.request.urlopen(urllib.request.Request(API + page, headers=UA), timeout=30).read().decode()
    return json.loads(raw)["parse"]["wikitext"]

def clean(s):
    s = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", s, flags=re.S)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    s = re.sub(r"\{\{[^{}]*\}\}", "", s)
    s = re.sub(r"<br\s*/?>", ", ", s)
    s = re.sub(r"<[^>]+>", "", s).replace("'''", "").replace("''", "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip(" ,|")

def split_cells(line):
    out, buf, depth, i = [], "", 0, 0
    while i < len(line):
        two = line[i:i+2]
        if two in ("[[", "{{"): depth += 1; buf += two; i += 2; continue
        if two in ("]]", "}}"): depth -= 1; buf += two; i += 2; continue
        if two == "||" and depth <= 0: out.append(buf); buf = ""; i += 2; continue
        buf += line[i]; i += 1
    return out + [buf]

def table(text):
    """Righe della tabella wiki come dizionari, con i rowspan gia' espansi."""
    text = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->", "", text, flags=re.S)
    rows = []
    for tb in re.findall(r"\{\|.*?\n\|\}", text, flags=re.S):
        head, span = None, {}
        for chunk in re.split(r"\n\|-[^\n]*", tb):
            lines = chunk.split("\n")
            hl = [l for l in lines if l.startswith("!")]
            if hl and head is None:
                head = [clean(c).lower() for l in hl for c in re.split(r"!!|\|\|", l[1:])]
                continue
            cells = []
            for l in lines:
                if l.startswith("{|") or l.startswith("|}"): continue
                if l.startswith("|"): cells += split_cells(l[1:])
                elif cells and l.strip(): cells[-1] += " " + l
            if not cells or not head: continue
            row, k = [], 0
            for col in range(len(head)):
                if span.get(col, (0,))[0] > 0:
                    n, v = span[col]; span[col] = (n - 1, v); row.append((v, True)); continue
                if k >= len(cells): row.append(("", False)); continue
                c = cells[k]; k += 1
                m = re.match(r"\s*((?:[a-z]+\s*=\s*(?:\"[^\"]*\"|'[^']*'|[\w:;%.-]+)\s*)+)\|(?!\|)(.*)$", c, re.S | re.I)
                n = 1
                if m:
                    r = re.search(r"rowspan\s*=\s*[\"']?(\d+)", m.group(1), re.I); n = int(r.group(1)) if r else 1; c = m.group(2)
                v = clean(c)
                if n > 1: span[col] = (n - 1, v)
                row.append((v, False))
            rows.append({h: v for h, v in zip(head, row)})
    return rows

MESI = "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre".split()

# titolo sezione wiki, nome serie nell'app, prefisso id, codice ComicsBox, tipo
FUORI = [
    ("Speciale Dylan Dog", "Speciale", "SP", "SPDYLNDG", "special"),
    ("Almanacco della Paura", "Almanacco della Paura", "ALM", "ALMPAURA", "special"),
    ("Dylan Dog Magazine", "Magazine", "MAG", "DYDGMAG", "special"),
    ("L'enciclopedia della Paura", "Enciclopedia della Paura", "ENC", "", "special"),
    ("Dylan Dog Gigante", "Gigante", "GIG", "DYDGIGAN", "special"),
    ("Dylan Dog Color Fest", "Color Fest", "CF", "DYDGCOLRF", "special"),
    ("Maxi Dylan Dog", "Maxi", "MAXI", "MAXIDDG", "special"),
    ("Dylan Dog: OldBoy", "OldBoy", "OB", "", "special"),
    ("Dylan Dog: OldBoy (seconda serie)", "OldBoy II", "OB2", "", "special"),
    ("Dylan Dog presenta: Daryl Zed", "Daryl Zed", "DZ", "", "special"),
    ("Dylan Dog/Batman", "Crossover", "BAT", "", "special"),
    ("One shot: Dylan Dog & Martin Mystère", "Crossover", "MM", "DYDGMRMY", "special"),
]

def pick(r, *names):
    for n in names:
        for h, v in r.items():
            if h.startswith(n): return v
    return ("", False)

def build(reg, fuori):
    out = []
    for m in re.finditer(r"^==\s*(\d{4})\s*==\s*$(.*?)(?=^==[^=]|\Z)", reg, re.M | re.S):
        for r in table(m.group(2)):
            num, title = pick(r, "nr")[0], pick(r, "titolo")[0]
            if not num or not title: continue
            mese = pick(r, "mese")[0].lower()
            it = dict(id="DD-" + num.replace(" ", "-"), series="Serie regolare", number=num, title=title, year=int(m.group(1)),
                      kind="special" if "bis" in num else "regular", label="Dylan Dog")
            mm = next((i + 1 for i, x in enumerate(MESI) if x in mese), 0)
            if mm: it["month"] = mm
            it.update(story=pick(r, "soggetto")[0], script=pick(r, "sceneggiatura")[0], art=pick(r, "disegni")[0], coverBy=pick(r, "copertina")[0])
            n = re.match(r"\d+$", num)
            if n: it["cb"] = f"DYLANDOG_{int(num):03d}"
            out.append(it)
    secs = {}
    for m in re.finditer(r"^(={2,3})\s*([^=].*?)\s*\1\s*$(.*?)(?=^={2,3}[^=]|\Z)", fuori, re.M | re.S):
        secs[clean(m.group(2))] = m.group(3)
    for sec, series, pre, cb, kind in FUORI:
        body = secs.get(sec) or next((v for k, v in secs.items() if k.startswith(sec + " - ")), None)
        if body is None: print("SEZIONE MANCANTE:", sec, list(secs)); continue
        cur, auto = None, 0
        for r in table(body):
            title = pick(r, "titolo")[0]
            num, cont = pick(r, "nr")
            if not title: continue
            if not any(h.startswith("nr") for h in r): auto += 1; num = str(auto); cont = False
            who = pick(r, "soggetto e sceneggiatura")[0]
            story, script, art = who or pick(r, "soggetto")[0], who or pick(r, "sceneggiatura")[0], pick(r, "disegni")[0]
            if cont and cur is not None:
                cur["stories"].append(dict(title=title, script=script, art=art)); continue
            y = re.search(r"(19|20)\d\d", pick(r, "anno")[0])
            cur = dict(id=f"{pre}-{num.replace(' ', '-')}", series=series, number=num, title=title, year=int(y.group()) if y else 0, kind=kind,
                       label={"SP": "Speciale", "MM": "Dylan Dog & Martin Mystère", "BAT": "Dylan Dog/Batman", "OB2": "OldBoy II"}.get(pre, series),
                       story=story, script=script, art=art, coverBy=pick(r, "copertina")[0], stories=[dict(title=title, script=script, art=art)])
            if cb and re.match(r"\d+$", num): cur["cb"] = f"{cb}_{int(num):03d}"
            out.append(cur)
    uniq = {}
    for i in out:                                  # stesso numero su due righe = un albo con due storie (es. n. 77)
        o = uniq.setdefault(i["id"], i)
        if o is not i:
            st = lambda x: dict(title=x["title"], script=x["script"], art=x["art"])
            o.setdefault("stories", [st(o)]).append(st(i))
    out = list(uniq.values())
    for i in out:
        if len(i.get("stories", [])) < 2: i.pop("stories", None)
        elif i["id"].startswith("DD-"): i["title"] = " / ".join(s["title"] for s in i["stories"])
        else: i["title"] = i["stories"][0]["title"] + " e altre storie"
    return out

CACHE = pathlib.Path(__file__).resolve().parent / "copertine_verificate.json"
LIMITE = 50  # secondi: oltre, ci si ferma e si riprende al lancio successivo

def verify(codes):
    """Controlla quali copertine esistono davvero, con poche connessioni e riprendendo da dove si era arrivati."""
    seen = json.loads(CACHE.read_text("utf-8")) if CACHE.exists() else {}
    end = time.time() + LIMITE
    def one(code):
        if time.time() > end: return code, None
        req = urllib.request.Request(f"https://www.comicsbox.it/cover/{code}.jpg", headers=UA, method="HEAD")
        try:
            with urllib.request.urlopen(req, timeout=8) as r: return code, r.headers.get_content_type().startswith("image/")
        except urllib.error.HTTPError as e: return code, (False if e.code == 404 else None)
        except Exception: return code, None
    with ThreadPoolExecutor(4) as ex:
        for code, ok in ex.map(one, [c for c in codes if c not in seen]):
            if ok is not None: seen[code] = ok
    CACHE.write_text(json.dumps(seen, indent=0, sort_keys=True), "utf-8")
    return seen

def oldboy_covers():
    """ComicsBox non ha gli OldBoy: copertine e schede dal sito ufficiale Bonelli."""
    u = "https://www.sergiobonelli.it/wp-json/wp/v2/product?search=oldboy&per_page=50&_embed=wp:featuredmedia&_fields=link,title,_links,_embedded"
    raw = json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read())
    out = {}
    for p in raw:
        m = re.fullmatch(r"Dylan Dog Oldboy (\d+)", p["title"]["rendered"].strip(), re.I)
        img = ((p.get("_embedded") or {}).get("wp:featuredmedia") or [{}])[0].get("source_url")
        if m and img: out["OB-" + m[1]] = (img, p["link"])
    return out

def finish(i, seen, ob):
    code = i.pop("cb", "")
    wiki_page = "Albi_di_Dylan_Dog" if i["id"].startswith("DD-") else "Albi_fuori_serie_di_Dylan_Dog"
    ok = code and seen.get(code) is not False   # non verificata: l'app prova comunque a caricarla
    i["source"] = f"https://www.comicsbox.it/albo/{code}" if ok else "https://it.wikipedia.org/wiki/" + wiki_page
    i["image"] = f"https://www.comicsbox.it/cover/{code}.jpg" if ok else ""
    if i["id"] in ob: i["image"], i["source"] = ob[i["id"]]
    return i

if __name__ == "__main__":
    d = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else None
    cat = build(wiki("Albi_di_Dylan_Dog", d and d / "wl.json"), wiki("Albi_fuori_serie_di_Dylan_Dog", d and d / "wf.json"))
    codes = [i["cb"] for i in cat if i.get("cb")]
    seen = verify(codes)
    print("copertine ancora da verificare:", sum(c not in seen for c in codes))
    ob = oldboy_covers()
    cat = [finish(i, seen, ob) for i in cat]
    (ROOT / "catalogo.json").write_text("[\n" + ",\n".join(json.dumps(i, ensure_ascii=False) for i in cat) + "\n]\n", "utf-8")
    print(len(cat), "albi")

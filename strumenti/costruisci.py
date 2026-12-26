#!/usr/bin/env python3
"""Dylan Vault - inserisce catalogo.json (piu' i dati gia' noti di novita.json) dentro index.html."""
import json, pathlib, re
R = pathlib.Path(__file__).resolve().parent.parent
cat = json.loads((R / "catalogo.json").read_text("utf-8"))
nov = {i["id"]: i for i in json.loads((R / "novita.json").read_text("utf-8"))["items"]}
for c in cat:
    n = nov.get(c["id"], {})
    for a, b in {"date": "date", "price": "listPrice", "pages": "pages", "barcode": "barcode", "image": "image"}.items():
        if n.get(a) and not c.get(b): c[b] = n[a]
    if n.get("source"): c["source"] = n["source"]
js = json.dumps(cat, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
p = R / "index.html"; s = p.read_text("utf-8")
s, k = re.subn(r"^const catalog=\[.*\];$", lambda m: "const catalog=" + js + ";", s, flags=re.M)
assert k == 1, "riga del catalogo non trovata"
p.write_text(s, "utf-8", newline="\n"); print(len(cat), "albi inseriti,", sum(bool(c["image"]) for c in cat), "con copertina")

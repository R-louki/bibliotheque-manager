import json, re, sys, pathlib

ROOT = pathlib.Path(__file__).parent
ORDER = ["drucker-eff", "grove", "scott", "lencioni", "collins", "sinek", "covey",
         "goldsmith", "kahneman", "christensen", "ocean", "antunes-korda", "sharqawi-rasail", "drucker-mgmt",
         "womack-lean", "liker", "goldratt", "ohno", "rother-shook", "rother-kata",
         "zhuo", "marquet", "doerr", "horowitz", "mcchrystal",
         "carnegie", "patterson", "voss", "cialdini", "newport", "clear",
         "dehaene", "brown", "young", "ericsson", "dweck",
         "harari", "frankl", "lebon", "taleb", "csikszentmihalyi", "morel"]

def parse(path):
    meta, branches = {}, []
    node = None
    para = []
    def flush():
        nonlocal para
        if para and node is not None:
            node["body"].append({"type": "p", "text": " ".join(para)})
        para = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if not branches and not line.startswith("===") and ":" in line and node is None:
            k, v = line.split(":", 1); meta[k.strip()] = v.strip(); continue
        if line.startswith("=== "):
            flush(); branches.append({"title": line[4:].strip(), "nodes": []}); node = None; continue
        if line.startswith("--- "):
            flush(); node = {"title": line[4:].strip(), "kw": "", "body": []}; branches[-1]["nodes"].append(node); continue
        if node is None:
            continue
        if line.startswith("kw:") and not node["body"] and not para:
            node["kw"] = line[3:].strip(); continue
        if line.startswith("- "):
            flush()
            if node["body"] and node["body"][-1]["type"] == "ul":
                node["body"][-1]["items"].append(line[2:].strip())
            else:
                node["body"].append({"type": "ul", "items": [line[2:].strip()]})
            continue
        if line.startswith("> "):
            flush()
            label, _, text = line[2:].partition(" | ")
            node["body"].append({"type": "callout", "label": label.strip(), "text": text.strip()})
            continue
        if not line.strip():
            flush(); continue
        para.append(line.strip())
    flush()
    def words_of(b):
        t = []
        for br in b:
            t.append(br["title"])
            for n in br["nodes"]:
                t.append(n["title"])
                for bl in n["body"]:
                    t.append(bl.get("text", "")); t.extend(bl.get("items", []))
        return len(re.findall(r"\w+", " ".join(t)))
    meta["y"] = int(meta["y"])
    meta.setdefault("section", "Business")   # Business | Islamiques | Scientifiques | Histoire
    meta["branches"] = branches
    meta["words"] = words_of(branches)
    return meta

books = []
for bid in ORDER:
    p = ROOT / "books" / f"{bid}.txt"
    if p.exists():
        books.append(parse(p))

QZ = json.loads((ROOT / "quizzes.json").read_text(encoding="utf-8"))
for b in books:
    b["quiz"] = QZ.get(b["id"], [])
for b in books:
    for br in b["branches"]:
        for n in br["nodes"]:
            if len(n["kw"]) > 44: print("  ! kw long", b["id"], len(n["kw"]), n["kw"])
            if len(n["title"]) > 38: print("  ! titre long", b["id"], n["title"])
    print(f'{b["id"]:14} {b["words"]:6} mots  ≈ {round(b["words"]/200)} min  '
          f'{len(b["branches"])} branches, {sum(len(x["nodes"]) for x in b["branches"])} nœuds')

data = json.dumps(books, ensure_ascii=False).replace("</", "<\\/")
tpl = (ROOT / "template.html").read_text(encoding="utf-8")
out = tpl.replace("/*__DATA__*/", data)
(ROOT / "bibliotheque-du-manager.html").write_text(out, encoding="utf-8")
print("OK", len(out) // 1024, "Ko")

# ---- Version en ligne (GitHub Pages + Supabase), en trois langues
import shutil, copy
import os
SITE = pathlib.Path(os.environ.get("SITE_DIR", str(ROOT.parent / "bibliotheque-manager")))
CFG = {"url": "https://tujlyauskqaqwgeppdnj.supabase.co", "key": "sb_publishable_ZogShztsynruEKwqF-oM8w_bcPMn3m-", "google": True}
DESC = {"fr": "{n} livres à forte valeur ajoutée (management, sciences, histoire…) en cartes mentales, avec quiz et suivi de progression sur tous vos appareils.",
        "en": "{n} high-value books (management, science, history…) as mind maps, with quizzes and progress tracking on all your devices.",
        "ar": "{n} كتابًا عالي القيمة (إدارة، علوم، تاريخ…) في شكل خرائط ذهنية، مع اختبارات ومتابعة للتقدّم على جميع أجهزتك."}

# ---- Coran (riwaya de Qalun) : inclus par défaut. WITH_QURAN=0 le retire (le dossier quran/ est alors supprimé du site).
QURAN_ON = os.environ.get("WITH_QURAN", "1") != "0"      # WITH_QURAN=0 pour construire sans le Coran
QURAN_CFG = {"on": QURAN_ON} if QURAN_ON else None
# Scheherazade New (SIL OFL) couvre tous les signes du texte de Qalun (Amiri Quran n'a pas U+065E ni U+06D2)
# La police est hébergée sur le site (sous-ensemble WOFF2 de Scheherazade New, SIL OFL) : plus de dépendance à Google Fonts,
# donc les signes propres à Qalun s'affichent même hors ligne ou si Google est bloqué.
# Police principale : KFGQPC Qaloon (Complexe du Roi Fahd). Sa licence (intégrée au fichier, voir quran/fonts/KFGQPC-LICENSE.txt)
# autorise l'usage, la copie et la distribution gratuits, mais interdit toute modification : le fichier TTF est donc servi
# tel quel (ni sous-ensemble, ni conversion). Le texte officiel utilise un codage propre à cette police (ex. ألف الوصل de « اهدنا »).
# Scheherazade New ne reste qu'en secours.
def qfont(root):
    return ('<style>@font-face{font-family:"KFGQPC Qaloon";src:url("' + root + 'quran/fonts/KFGQPC-Qaloon-v0.10.ttf") format("truetype");font-display:swap}'
            '@font-face{font-family:"Scheherazade New";src:url("' + root + 'quran/fonts/ScheherazadeNew-Quran.woff2") format("woff2");font-display:swap}</style>\n'
            '<link rel="preload" as="font" type="font/ttf" crossorigin href="' + root + 'quran/fonts/KFGQPC-Qaloon-v0.10.ttf">\n')

def build_quran(site):
    qd = site / "quran"
    if qd.exists(): shutil.rmtree(qd)
    if not QURAN_ON: return "désactivé (WITH_QURAN=0) — dossier quran/ retiré du site"
    src = ROOT / "quran"
    data = json.loads((src / "qalun.json").read_text(encoding="utf-8"))
    hmap = json.loads((src / "map_to_hafs.json").read_text(encoding="utf-8"))
    import re
    (qd / "s").mkdir(parents=True)
    if (src / "fonts").exists(): shutil.copytree(src / "fonts", qd / "fonts")
    if (src / "tamal.json").exists(): shutil.copy(src / "tamal.json", qd / "tamal.json")   # cartes « تأمل اليوم »
    # ---- pages du mushaf (604) : chaque verset est placé sur sa page ; un verset à cheval sur deux pages est coupé
    # au prorata des lignes occupées sur chaque page (les données du Complexe donnent page et lignes par verset, pas par mot)
    (qd / "p").mkdir()
    maxline = {}
    for sh in data["surahs"]:
        for a in sh["ayat"]:
            pg = [int(x) for x in re.findall(r"\d+", a["p"])]
            if len(pg) == 1: maxline[pg[0]] = max(maxline.get(pg[0], 0), a["l"][1])
            else: maxline[pg[-1]] = max(maxline.get(pg[-1], 0), a["l"][1])
    pages = {p: {"p": p, "j": None, "items": []} for p in range(1, 605)}
    nsplit = 0
    for sh in data["surahs"]:
        for i, a in enumerate(sh["ayat"]):
            pg = [int(x) for x in re.findall(r"\d+", a["p"])]; first, last = pg[0], pg[-1]
            plist = list(range(first, last + 1))
            if a["n"] == 1:
                pages[first]["items"].append({"k": "h", "s": sh["n"], "name": sh["name"]})
                if sh["n"] != 9: pages[first]["items"].append({"k": "b"})
            words = a["t"].split(" ")
            if len(plist) == 1: segs = [(first, words)]
            else:
                nsplit += 1
                wts = []
                for ix, p in enumerate(plist):
                    tot = maxline.get(p, 15)
                    wts.append(max(1, tot - a["l"][0] + 1) if ix == 0 else (max(1, a["l"][1]) if ix == len(plist) - 1 else tot))
                W, cum, segs, tw = len(words), 0, [], sum(wts)
                for ix, p in enumerate(plist):
                    if ix == len(plist) - 1: cnt = W - cum
                    else: cnt = min(max(1, round(W * wts[ix] / tw)), W - cum - (len(plist) - ix - 1))
                    segs.append((p, words[cum:cum + cnt])); cum += cnt
            for ix, (p, ws) in enumerate(segs):
                pages[p]["items"].append({"k": "v", "s": sh["n"], "n": a["n"], "t": " ".join(ws), "a": ix == 0, "z": ix == len(segs) - 1, "h": hmap[sh["n"] - 1][i]})
                if pages[p]["j"] is None: pages[p]["j"] = a["j"]
    for p, pg in pages.items():
        assert pg["items"], f"page {p} vide"
        (qd / "p" / f"{p:03d}.json").write_text(json.dumps(pg, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    index = {"basmala": data["basmala"], "riwaya": data["riwaya"], "source": data["source"]["texte"], "verification": data["verification"]["limite"],
             "surahs": []}
    for sh in data["surahs"]:
        n = sh["n"]; ay = []
        for i, a in enumerate(sh["ayat"]):
            ay.append({"n": a["n"], "t": a["t"], "p": a["p"], "h": hmap[n - 1][i]})
        (qd / "s" / f"{n:03d}.json").write_text(json.dumps({"n": n, "name": sh["name"], "ayat": ay}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        index["surahs"].append({"n": n, "name": sh["name"], "count": len(ay), "page": sh["ayat"][0]["p"]})
    (qd / "index.json").write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    for key in ("muyassar", "saadi"):
        t = json.loads((src / "tafsir" / f"{key}.json").read_text(encoding="utf-8"))
        (qd / "t" / key).mkdir(parents=True)
        (qd / "t" / "index.json").write_text(json.dumps({"muyassar": json.loads((src / "tafsir" / "muyassar.json").read_text(encoding="utf-8"))["info"], "saadi": json.loads((src / "tafsir" / "saadi.json").read_text(encoding="utf-8"))["info"]}, ensure_ascii=False), encoding="utf-8")
        for s, arr in enumerate(t["t"], 1):
            (qd / "t" / key / f"{s:03d}.json").write_text(json.dumps(arr, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    return "activé : %d sourates, %d versets" % (len(index["surahs"]), sum(x["count"] for x in index["surahs"]))

def load_tr(lang):
    d = ROOT / "i18n" / lang
    ui = json.loads((d / "ui.json").read_text(encoding="utf-8")) if (d / "ui.json").exists() else {"dict": {}, "pats": [], "cats": {}}
    bt = {}
    if (d / "books").exists():
        for f in (d / "books").glob("*.json"):
            bt[f.stem] = json.loads(f.read_text(encoding="utf-8"))
    return ui, bt

nfull = {}
def parse_body(path):
    txt = path.read_text(encoding="utf-8")
    tmp = "y: 0\n" + txt
    import tempfile
    q = pathlib.Path(tempfile.gettempdir()) / "_pb.txt"; q.write_text(tmp, encoding="utf-8")
    return parse(q)["branches"]

def translate_books(lang):
    bs = copy.deepcopy(books)
    for b in bs: b["bodyLang"] = "fr"; b["catId"] = b["cat"]   # catId = catégorie d'origine (FR), stable pour les icônes
    if lang == "fr": return bs, {"dict": {}, "pats": []}, 0
    ui, bt = load_tr(lang)
    n = 0
    for b in bs:
        b["cat"] = ui.get("cats", {}).get(b["cat"], b["cat"])
        b["p"] = re.sub(r"≈ (\d+) p\.", ui.get("pages", r"≈ \1 p."), b["p"])
        tr = bt.get(b["id"])
        if not tr: continue
        n += 1
        for k in ("t", "pitch", "center"):
            if tr.get(k): b[k] = tr[k]
        for i, br in enumerate(tr.get("br", [])):
            if i >= len(b["branches"]): break
            B = b["branches"][i]; B["title"] = br[0]
            for j, nd in enumerate(br[1]):
                if j >= len(B["nodes"]): break
                B["nodes"][j]["title"] = nd[0]
                if len(nd) > 1 and nd[1]: B["nodes"][j]["kw"] = nd[1]
                if len(nd) > 2 and nd[2]: B["nodes"][j]["body"] = nd[2]
        if tr.get("body"): b["bodyLang"] = lang
        fp = ROOT / "i18n" / lang / "full" / f'{b["id"]}.txt'
        if fp.exists():
            fb = parse_body(fp)
            same = len(fb) == len(b["branches"]) and all(len(x["nodes"]) == len(y["nodes"]) for x, y in zip(fb, b["branches"]))
            if not same:
                print("  ! structure différente", lang, b["id"])
            else:
                for x, y in zip(fb, b["branches"]):
                    for nx, ny in zip(x["nodes"], y["nodes"]):
                        ny["body"] = nx["body"]
                b["bodyLang"] = lang
                nfull[lang] = nfull.get(lang, 0) + 1
        if tr.get("quiz"):
            b["quiz"] = [{"q": q[0], "o": q[1], "a": b["quiz"][k]["a"], "e": q[2]} for k, q in enumerate(tr["quiz"]) if k < len(b["quiz"])]
        tw = []
        for B in b["branches"]:
            tw.append(B["title"])
    return bs, {"dict": ui.get("dict", {}), "pats": ui.get("pats", [])}, n

def page(lang, out_html, root):
    head, sep, body = out_html.partition("</style>")
    head = head.replace('<meta name="claude:viewport-fit-sides" content="cover">\n', '')
    ui = TR_UI[lang]
    title = ui["dict"].get("Bibliothèque du Manager", "Bibliothèque du Manager")
    head = head.replace("<title>Bibliothèque du Manager</title>", "<title>" + title + "</title>")
    return ("<!doctype html>\n<html lang=\"" + lang + "\" dir=\"" + ("rtl" if lang == "ar" else "ltr") + "\">\n<head>\n<meta charset=\"utf-8\">\n"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1,viewport-fit=cover\">\n"
        "<meta name=\"description\" content=\"" + DESC[lang].format(n=len(books)) + "\">\n"
        "<link rel=\"manifest\" href=\"" + root + "manifest.webmanifest\">\n<meta name=\"theme-color\" content=\"#f4f5f0\">\n"
        "<link rel=\"icon\" type=\"image/png\" href=\"" + root + "icons/icon-192.png\">\n<link rel=\"apple-touch-icon\" href=\"" + root + "icons/apple-touch-icon.png\">\n"
        "<link rel=\"alternate\" hreflang=\"fr\" href=\"" + root + "\"><link rel=\"alternate\" hreflang=\"en\" href=\"" + root + "en/\"><link rel=\"alternate\" hreflang=\"ar\" href=\"" + root + "ar/\">\n"
        "<meta name=\"apple-mobile-web-app-capable\" content=\"yes\">\n<meta name=\"apple-mobile-web-app-title\" content=\"" + title + "\">\n"
        "<style>html{color-scheme:light}:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0;font:14px/1.4 system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>\n"
        + (qfont(root) if QURAN_ON else "") + head + sep + "\n<script src=\"" + root + "vendor/supabase.js\"></script>\n"
        "<script>window.SUPA_CFG=" + json.dumps(CFG) + ";window.QURAN=" + json.dumps(QURAN_CFG) + ";window.LANG=" + json.dumps(lang) + ";window.SITE_ROOT=" + json.dumps(root) + ";window.I18N=" + json.dumps(ui, ensure_ascii=False).replace("</", "<\\/") + ";</script>\n</head>\n<body>\n" + body.lstrip("\n") + "\n<link rel=\"stylesheet\" href=\"" + root + "ui.css\">\n<script src=\"" + root + "ui.js\"></script>\n</body>\n</html>\n")

TR_UI = {}
pages = {}
for lang in ("fr", "en", "ar"):
    bs, ui, n = translate_books(lang); TR_UI[lang] = ui
    d = json.dumps(bs, ensure_ascii=False).replace("</", "<\\/")
    pages[lang] = page(lang, tpl.replace("/*__DATA__*/", d), "./" if lang == "fr" else "../")
    if lang != "fr": print(f"  {lang}: {n}/{len(bs)} livres traduits, {nfull.get(lang,0)} textes complets, {len(ui['dict'])} chaînes UI")

if SITE.exists():
    (SITE / "index.html").write_text(pages["fr"], encoding="utf-8")
    for lang in ("en", "ar"):
        (SITE / lang).mkdir(exist_ok=True); (SITE / lang / "index.html").write_text(pages[lang], encoding="utf-8")
    v = SITE / "vendor"; v.mkdir(exist_ok=True)
    src = pathlib.Path("/tmp/claude-0/-home-claude/23635339-aa1c-5e6c-bc9b-58e1161d2c2a/scratchpad/sb/package/dist/umd")
    for f in src.glob("*.js"): shutil.copy(f, v / f.name)
    (SITE / ".nojekyll").write_text("")
    for f in ("ui.css", "ui.js"): shutil.copy(ROOT / f, SITE / f)   # mise à jour d'interface (navigation, boutons, animations)
    # Textes français alignés (traduction au toucher des pages EN/AR) : un fichier par livre, chargé à la demande.
    # Chaque nœud EN/AR a exactement la même suite de blocs que le français (vérifié : 871 nœuds sur 871).
    frd = SITE / "frtext"
    if frd.exists(): shutil.rmtree(frd)
    frd.mkdir()
    def _blk(bl):
        if bl["type"] == "p": return {"t": "p", "x": bl["text"]}
        if bl["type"] == "ul": return {"t": "ul", "i": bl["items"]}
        return {"t": "c", "l": bl.get("label", ""), "x": bl["text"]}
    nfr = 0
    for b in books:
        if not any((ROOT / "i18n" / l / "full" / f'{b["id"]}.txt').exists() for l in ("en", "ar")): continue
        data = [[[_blk(bl) for bl in nd["body"]] for nd in br["nodes"]] for br in b["branches"]]
        (frd / f'{b["id"]}.json').write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); nfr += 1
    print("Textes français alignés :", nfr)
    print("Coran :", build_quran(SITE))
    sys.path.insert(0, str(ROOT)); import pwa
    print("PWA", pwa.build(SITE, pages["fr"] + pages["en"] + pages["ar"]))
    print("SITE OK", len(pages["fr"])//1024, "Ko")

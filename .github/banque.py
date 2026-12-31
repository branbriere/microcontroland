"""Microcontrôland : page « Banque centrale » (FR) et « Central Bank » (EN).

Demande de Bran (31/12/2026) : un onglet « Banque centrale » dans le menu Institutions et sa page, avec les statistiques
de ses actions sur l'octet. Facette satirique (site du journal) ; chiffres exacts, tous lus dans le seul fichier brut
publié chaque soir dans le dépôt microcontroland-data (SHA-256 vérifié avec le manifeste). Aucun chiffre n'est inventé.

Ce que la passerelle publie (firmware 0.12.1 et suivants), et seulement après l'ouverture de la Banque :
  · etat.banque = {gouverneur, mode « aux ordres » | « independant », niveauPrix (1 = naissance), masse} ;
  · etat.jour.imprime = ce que la Banque a imprimé dans la journée (mêmes unités que la masse) ;
  · evenements[] de type « B » : impression (sous 0), refus d'imprimer (sous 1), valeur de l'octet du dimanche (sous 2).

Règles en mots (le firmware n'est pas public) : le gouverneur est un citoyen sans fonction tiré au sort à la naissance
de la Banque ; il n'a aucun pouvoir. Si le président réprime fort (plus de la moitié de l'échelle), la Banque est aux
ordres : quand les caisses ne suffisent pas pour une subvention ou le revenu minimum, elle imprime la différence, au plus
5 % de la masse monétaire par jour, et les prix montent d'autant. Sinon elle est indépendante et refuse d'imprimer.

Ce que le script écrit :
  · banque.json            archive, un soir par entrée, jamais réécrite ;
  · banque.html, en/banque.html  la page (graphiques SVG écrits ici, lisibles sans JavaScript).

Audit des déblocages : tant qu'aucun brut ne contient etat.banque, la page dit seulement « en attente d'évolution de la
civilisation » et rien n'est calculé. Une banque indépendante qui n'imprime rien et un historique vide sont des cas prévus.
L'octet n'a aucune valeur réelle. La passerelle ne change pas. Licence MIT. Version 1.0, 31 décembre 2026 (firmware 0.12.3).

  python3 .github/banque.py <racine du site> [--source <dépôt de données ou URL>] [--attendre <secondes>]
"""
import hashlib
import importlib.util
import json
import sys
import time
from pathlib import Path

BASE = "https://www.microcontroland.org/"
SOURCE = "https://raw.githubusercontent.com/branbriere/microcontroland-data/main/"
REGIONS = ["Mines", "Champs", "Raffineries", "Barrage", "Port", "Ville"]
COMMUNIQUES_VISIBLES = 30

A = None   # module atelier.py : même lecture des données, mêmes en-têtes (chargé dans main)


def module(racine, nom):
    spec = importlib.util.spec_from_file_location(nom, racine / ".github" / f"{nom}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def e(x):
    return A.e(x)


# ---------------------------------------------------------------- les chiffres d'un soir

def nombre_ou_rien(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def chiffres(brut):
    """Entrée de l'archive pour un soir, ou None si la Banque n'existe pas encore dans ce brut."""
    etat = brut.get("etat") or {}
    b = etat.get("banque")
    if not isinstance(b, dict):
        return None
    jour = etat.get("jour") if isinstance(etat.get("jour"), dict) else None
    gid = b.get("gouverneur")
    region = None
    for c in brut.get("citoyens") or []:
        if isinstance(c, dict) and c.get("id") == gid:
            region = c.get("region")
    pres = (brut.get("pays") or {}).get("president")
    com = []
    for ev in brut.get("evenements") or []:
        if isinstance(ev, dict) and ev.get("type") == "B":
            t = ev.get("texte") or {}
            com.append({"heure": ev.get("heure"), "sous": ev.get("sous"), "a": ev.get("a"), "fr": t.get("fr"), "en": t.get("en")})
    return {
        "date": brut.get("date"), "jourEre": brut.get("jourEre"), "edition": brut.get("edition"), "firmware": brut.get("firmware"),
        "gouverneur": gid, "regionGouverneur": region,
        "mode": "aux ordres" if b.get("mode") == "aux ordres" else "independant",
        "niveauPrix": nombre_ou_rien(b.get("niveauPrix")), "masse": nombre_ou_rien(b.get("masse")),
        "imprime": nombre_ou_rien(jour.get("imprime")) if jour else None,
        "caisses": nombre_ou_rien(etat.get("caisses")),
        "president": bool(pres),
        "communiques": com,
    }


def pct_imprime(j):
    """Part de la masse monétaire imprimée ce jour-là, en %, comme le journal (imprimé / masse)."""
    if j.get("imprime") is None or not j.get("masse"):
        return None
    return 100.0 * j["imprime"] / j["masse"]


def valeur_octet(j):
    """Valeur de l'octet en % de sa valeur à la naissance de la Banque (100 = naissance)."""
    p = j.get("niveauPrix")
    return 100.0 / p if p else None


# ---------------------------------------------------------------- textes

T = {
    "fr": {
        "titre": "Banque centrale", "haut": "Institutions · Économie",
        "slogan": ("Elle imprime quand on le lui demande.", "Elle refuse quand on ne lui demande rien."),
        "chapo": "La Banque centrale de Microcontrôland gère l'octet national. Son gouverneur est un citoyen tiré au sort. "
                 "Il n'a aucun pouvoir, et il le dit. Tout dépend de l'humeur du palais.",
        "desc": "La Banque centrale de Microcontrôland : son gouverneur sans pouvoir, ce qu'elle imprime et ce que vaut l'octet, "
                "calculés chaque soir à partir des données brutes publiées.",
        "attente": "La Banque centrale n'existe pas encore. En attente d'évolution de la civilisation.",
        "soir": "Situation au soir du {d}, édition n° {n}.",
        "gouv_h": "Le gouverneur",
        "gouv": "{nom}, citoyen n° {n} ({r}), gouverneur depuis le {d}.",
        "gouv_pouvoir": "Pouvoirs du gouverneur : aucun. Il le dit lui-même, et c'est la seule déclaration que la Banque n'a jamais démentie.",
        "mode_h": "Ce soir, la Banque est…",
        "mode": {"independant": ("indépendante", "Elle refuse d'imprimer. Le palais peut demander, elle répondra non, poliment."),
                 "aux ordres": ("aux ordres du palais", "Si les caisses ne suffisent plus, elle imprime la différence. Le gouverneur signe ce qu'on lui tend.")},
        "tuiles": {"jours": "jours d'existence", "indep": "jours indépendante", "ordres": "jours aux ordres",
                   "jours_imp": "jours où elle a imprimé", "valeur": "valeur de l'octet (100 = naissance)"},
        "rien": "Rien imprimé depuis la naissance de la Banque. Le gouverneur refuse, ou personne ne lui a rien demandé : la Banque ne précise pas.",
        "g_valeur": ("Ce que vaut l'octet", "Valeur de l'octet par rapport au jour de la naissance de la Banque (100). Chaque impression la fait baisser."),
        "g_imprime": ("Ce que la Banque imprime", "Octets imprimés chaque jour, en % de la masse monétaire. Sous les barres : la Banque était indépendante (gris) ou aux ordres (rouge)."),
        "leg_indep": "indépendante", "leg_ordres": "aux ordres", "pas_de_mesure": "pas de mesure ce jour-là",
        "com_h": "Les communiqués du gouverneur",
        "com_vide": "Aucun communiqué pour l'instant. Le gouverneur attend qu'on lui demande quelque chose, ce qui n'arrive que si les caisses sont vides.",
        "regles_h": "Comment ça marche",
        "regles": [
            "Le gouverneur est un citoyen sans fonction, tiré au sort le soir de la naissance de la Banque. Il ne décide rien.",
            "Si le président réprime fort (plus de la moitié de l'échelle), la Banque est aux ordres. Sinon, elle est indépendante. Le mode se recalcule chaque heure.",
            "Aux ordres : quand les caisses de l'État ne suffisent pas à payer une subvention ou le revenu minimum, la Banque imprime ce qui manque, au plus 5 % de la masse monétaire par jour. Les prix montent d'autant, et l'octet vaut un peu moins.",
            "Indépendante : elle refuse d'imprimer. La dépense attend des jours meilleurs.",
            "La masse monétaire est le revenu national d'une journée (moyenne glissante). L'octet n'a aucune valeur réelle.",
        ],
        "question": "Question au lecteur", "q": "Une banque indépendante protège-t-elle l'octet, ou seulement le gouverneur ?",
        "verifier": "Vérifier : {brut} du soir et {arch} (tous les soirs).", "brut": "le fichier brut", "arch": "banque.json",
        "pied": "Chiffres lus dans le fichier brut de chaque soir (etat.banque, etat.jour.imprime et communiqués « B »). Aucun chiffre n'est retouché.",
        "jours_u": "j",
    },
    "en": {
        "titre": "Central Bank", "haut": "Institutions · Economy",
        "slogan": ("It prints when asked.", "It refuses when nobody asks."),
        "chapo": "The Central Bank of Microcontrôland looks after the national byte. Its governor is a citizen chosen by lot. "
                 "The governor has no power, and says so. Everything depends on the palace's mood.",
        "desc": "The Central Bank of Microcontrôland: its powerless governor, what it prints and what the byte is worth, "
                "computed every evening from the published raw data.",
        "attente": "The Central Bank does not exist yet. Awaiting the evolution of civilisation.",
        "soir": "As of the evening of {d}, issue no. {n}.",
        "gouv_h": "The governor",
        "gouv": "{nom}, citizen no. {n} ({r}), governor since {d}.",
        "gouv_pouvoir": "Powers of the governor: none. The governor says so, and it is the only statement the Bank has never denied.",
        "mode_h": "Tonight the Bank is…",
        "mode": {"independant": ("independent", "It refuses to print. The palace may ask; the answer will be a polite no."),
                 "aux ordres": ("taking orders from the palace", "If the coffers run short, it prints the difference. The governor signs whatever is put on the desk.")},
        "tuiles": {"jours": "days in existence", "indep": "days independent", "ordres": "days taking orders",
                   "jours_imp": "days it printed", "valeur": "value of the byte (100 = birth)"},
        "rien": "Nothing printed since the Bank was born. Either the governor refuses or nobody has asked: the Bank does not say which.",
        "g_valeur": ("What the byte is worth", "Value of the byte compared with the day the Bank was born (100). Every print run pushes it down."),
        "g_imprime": ("What the Bank prints", "Bytes printed each day, as a % of the money supply. Under the bars: the Bank was independent (grey) or taking orders (red)."),
        "leg_indep": "independent", "leg_ordres": "taking orders", "pas_de_mesure": "no reading that day",
        "com_h": "The governor's statements",
        "com_vide": "No statement yet. The governor is waiting to be asked for something, which only happens when the coffers are empty.",
        "regles_h": "How it works",
        "regles": [
            "The governor is a citizen with no other office, chosen by lot on the evening the Bank was born, who decides nothing.",
            "If the president is highly repressive (more than half-way up the scale), the Bank takes orders. Otherwise it is independent. The mode is recalculated every hour.",
            "Taking orders: when the State's coffers cannot cover a subsidy or the minimum income, the Bank prints the shortfall, up to 5% of the money supply a day. Prices rise accordingly, and the byte is worth a little less.",
            "Independent: it refuses to print. The spending waits for better days.",
            "The money supply is one day of national income (a moving average). The byte has no real value.",
        ],
        "question": "Question for the reader", "q": "Does an independent bank protect the byte, or only the governor?",
        "verifier": "Check: tonight's {brut} and {arch} (every evening).", "brut": "raw file", "arch": "banque.json",
        "pied": "Figures read from each evening's raw file (etat.banque, etat.jour.imprime and \"B\" statements). No figure is altered.",
        "jours_u": "d",
    },
}

STYLE = """<style>
.bq-slogan{font:600 13px var(--f-data);color:var(--muted);margin:4px 0 14px}
.bq-carte{border:1px solid var(--rule);background:var(--sheet);padding:12px 14px;margin:0 0 18px}
.bq-carte h2{margin-top:0}
.bq-mode{border-left:4px solid var(--neutral);padding:6px 0 6px 12px;margin:10px 0}
.bq-mode.ordres{border-left-color:var(--down)}
.bq-mode b{font-size:1.15em}
.bq-tuiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:14px 0 18px}
.bq-tuile{border:1px solid var(--rule);background:var(--sheet);padding:10px 12px}
.bq-tuile b{display:block;font:700 26px var(--f-data);line-height:1.1}
.bq-tuile span{font:12.5px var(--f-data);color:var(--muted)}
.bq-carte svg{width:100%;height:auto;display:block;margin:8px 0;font-family:var(--f-data)}
.bq-carte text{fill:var(--ink);font-size:13px}.bq-carte text.mu{fill:var(--muted)}
.bq-carte line.ax{stroke:var(--rule)}
.bq-ligne{stroke:var(--warn);fill:none;stroke-width:2.2}.bq-point{fill:var(--warn)}
.bq-barre{fill:var(--warn)}.bq-indep{fill:var(--neutral);opacity:.45}.bq-ordres{fill:var(--down)}
.bq-leg{display:flex;flex-wrap:wrap;gap:6px 16px;font:12.5px var(--f-data);color:var(--muted);margin:4px 0}
.bq-leg i{display:inline-block;width:11px;height:11px;margin-right:5px;vertical-align:-1px}
.bq-com{list-style:none;padding:0;margin:0}
.bq-com li{border-bottom:1px dotted var(--rule);padding:6px 0}
.bq-com small{color:var(--muted);font-family:var(--f-data)}
.bq-q{font-style:italic}
</style>"""


# ---------------------------------------------------------------- petits graphiques SVG (sans bibliothèque)

def courbe(xs, vals, largeur=520):
    """Valeur de l'octet (100 = naissance). L'échelle part de la plus basse valeur arrondie, jamais au-dessus de 90."""
    H, bas, haut, gauche = 200, 170, 12, 38
    n = len(xs)
    connus = [v for v in vals if v is not None] or [100.0]
    mini = min(90.0, 10 * int(min(connus) // 10))
    maxi = 100.0
    def X(i):
        return gauche + (largeur - gauche - 10) * (i / (n - 1) if n > 1 else 0.5)
    def Y(v):
        return bas - (bas - haut) * (v - mini) / (maxi - mini)
    out = []
    for p in (mini, (mini + maxi) / 2, maxi):
        out.append(f'<line class="ax" x1="{gauche}" y1="{Y(p):.1f}" x2="{largeur - 10}" y2="{Y(p):.1f}"/><text x="0" y="{Y(p) + 4:.1f}" class="mu">{p:g}</text>')
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals) if v is not None)
    if pts:
        out.append(f'<polyline class="bq-ligne" points="{pts}"/>')
    if vals and vals[-1] is not None:
        out.append(f'<circle class="bq-point" cx="{X(n - 1):.1f}" cy="{Y(vals[-1]):.1f}" r="3.5"/>')
    for i in sorted({0, n - 1, n // 2}):
        if 0 <= i < n:
            ancre = "start" if i == 0 and n > 1 else ("end" if i == n - 1 and n > 1 else "middle")
            out.append(f'<text x="{X(i):.1f}" y="{bas + 20}" text-anchor="{ancre}" class="mu">{e(xs[i])}</text>')
    return f'<svg viewBox="0 0 {largeur} {H}" role="img">{"".join(out)}</svg>'


def barres(xs, vals, modes, lg, largeur=520):
    """Barres du % imprimé, bande du mode dessous. 0 % = pas de barre ; None = pas de mesure (rien dessiné)."""
    H, bas, haut, gauche = 214, 160, 12, 38
    n = len(xs)
    maxi = max([v for v in vals if v] + [1.0])
    maxi = float(int(maxi) + 1) if maxi > 1 else 1.0
    pas = (largeur - gauche - 10) / max(n, 1)
    l = max(1.0, pas * 0.7)
    out = []
    for p in (0, maxi / 2, maxi):
        y = bas - (bas - haut) * p / maxi
        out.append(f'<line class="ax" x1="{gauche}" y1="{y:.1f}" x2="{largeur - 10}" y2="{y:.1f}"/><text x="0" y="{y + 4:.1f}" class="mu">{nombre(p, lg)} %</text>')
    for i, (v, m) in enumerate(zip(vals, modes)):
        x = gauche + i * pas + (pas - l) / 2
        if v:
            h = (bas - haut) * v / maxi
            out.append(f'<rect class="bq-barre" x="{x:.1f}" y="{bas - h:.1f}" width="{l:.1f}" height="{h:.1f}"><title>{e(xs[i])} : {nombre(v, lg)} %</title></rect>')
        out.append(f'<rect class="{"bq-ordres" if m == "aux ordres" else "bq-indep"}" x="{gauche + i * pas:.1f}" y="{bas + 6}" width="{pas + 0.2:.1f}" height="10"/>')
    for i in sorted({0, n - 1, n // 2}):
        if 0 <= i < n:
            ancre, x = ("start", gauche + i * pas) if i == 0 and n > 1 else (("end", gauche + (i + 1) * pas) if i == n - 1 and n > 1 else ("middle", gauche + (i + 0.5) * pas))
            out.append(f'<text x="{x:.1f}" y="{bas + 36}" text-anchor="{ancre}" class="mu">{e(xs[i])}</text>')
    return f'<svg viewBox="0 0 {largeur} {H}" role="img">{"".join(out)}</svg>'


def nombre(v, lg, d=1):
    s = f"{v:.{d}f}".rstrip("0").rstrip(".") if d else f"{v:.0f}"
    return s.replace(".", ",") if lg == "fr" else s


def date_courte(iso, lg):
    try:
        a, m, j = (int(x) for x in iso.split("-"))
    except (ValueError, AttributeError):
        return iso or ""
    return f"{j}/{m}" if lg == "fr" else f"{j} {A.MOIS['en'][m - 1][:3]}"


def region_nom(r, lg):
    return A.REGION_EN.get(r, r) if lg == "en" else r


# ---------------------------------------------------------------- la page

def corps_ouvert(js, noms, lg, pre, ere):
    t = T[lg]
    j = js[-1]
    naissance = js[0]
    out = [f'<p class="compte">{e(t["soir"].format(d=A.date_longue(j["date"], lg), n=j.get("edition")))}</p>']
    # Le gouverneur et le mode du soir
    gid = j.get("gouverneur")
    nom = noms.get(gid) or (f"Citizen no. {gid}" if lg == "en" else f"Citoyen n° {gid}")
    depuis = next((x["date"] for x in js if x.get("gouverneur") == gid), naissance["date"])
    mot, phrase = t["mode"][j["mode"]]
    out.append(f'<section class="bq-carte"><h2>{e(t["gouv_h"])}</h2>'
               f'<p>{e(t["gouv"].format(nom=nom, n=gid, r=region_nom(j.get("regionGouverneur") or "?", lg), d=A.date_longue(depuis, lg)))}</p>'
               f'<p><i>{e(t["gouv_pouvoir"])}</i></p>'
               f'<div class="bq-mode{" ordres" if j["mode"] == "aux ordres" else ""}"><p>{e(t["mode_h"])} <b>{e(mot)}</b></p><p>{e(phrase)}</p></div></section>')
    # Les chiffres clés
    n_ordres = sum(1 for x in js if x["mode"] == "aux ordres")
    n_imp = sum(1 for x in js if (x.get("imprime") or 0) > 0)
    val = valeur_octet(j)
    tu = t["tuiles"]
    tuiles = [(str(len(js)), tu["jours"]), (str(len(js) - n_ordres), tu["indep"]), (str(n_ordres), tu["ordres"]),
              (str(n_imp), tu["jours_imp"]), (nombre(val, lg) if val is not None else "—", tu["valeur"])]
    out.append('<div class="bq-tuiles">' + "".join(f'<div class="bq-tuile"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in tuiles) + "</div>")
    xs = [date_courte(x["date"], lg) for x in js]
    # Ce que vaut l'octet
    ti, so = t["g_valeur"]
    out.append(f'<section class="bq-carte" id="valeur"><h2>{e(ti)}</h2><p>{e(so)}</p>{courbe(xs, [valeur_octet(x) for x in js])}</section>')
    # Ce que la Banque imprime
    ti, so = t["g_imprime"]
    vals = [pct_imprime(x) for x in js]
    leg = (f'<p class="bq-leg"><span><i class="bq-barre" style="background:var(--warn)"></i>% {"imprimé" if lg == "fr" else "printed"}</span>'
           f'<span><i style="background:var(--neutral);opacity:.45"></i>{e(t["leg_indep"])}</span>'
           f'<span><i style="background:var(--down)"></i>{e(t["leg_ordres"])}</span></p>')
    rien = "" if n_imp else f'<p>{e(t["rien"])}</p>'
    out.append(f'<section class="bq-carte" id="imprime"><h2>{e(ti)}</h2><p>{e(so)}</p>{barres(xs, vals, [x["mode"] for x in js], lg)}{leg}{rien}</section>')
    # Les communiqués (les plus récents d'abord)
    com = [(x["date"], c) for x in js for c in x.get("communiques") or []]
    com = list(reversed(com))[:COMMUNIQUES_VISIBLES]
    if com:
        items = "".join(f'<li>{e(c.get(lg) or c.get("fr") or "")}<br><small>{e(A.date_longue(d, lg))}</small></li>' for d, c in com)
        out.append(f'<section class="bq-carte" id="communiques"><h2>{e(t["com_h"])}</h2><ul class="bq-com">{items}</ul></section>')
    else:
        out.append(f'<section class="bq-carte" id="communiques"><h2>{e(t["com_h"])}</h2><p>{e(t["com_vide"])}</p></section>')
    # Les règles en mots
    out.append(f'<section class="bq-carte" id="regles"><h2>{e(t["regles_h"])}</h2><ul>' + "".join(f"<li>{e(r)}</li>" for r in t["regles"]) + "</ul>"
               f'<p class="bq-q"><b>{e(t["question"])}{" :" if lg == "fr" else ":"}</b> {e(t["q"])}</p></section>')
    brut = f'<a href="{A.DONNEES}donnees/ere-{ere:03d}/quotidien/{e(j["date"])}.json">{e(t["brut"])}</a>'
    lien_arch = f'<a href="{pre}banque.json">{e(t["arch"])}</a>'
    out.append(f'<p>{t["verifier"].format(brut=brut, arch=lien_arch)}</p>')
    return "".join(out)


def page(arch, latest, noms, lg):
    t, P = T[lg], A.L[lg]
    pre = "../" if lg == "en" else ""
    autre_lg, autre_nom, autre_rss, autre_titre = P["autre"]
    fr_url, en_url = BASE + "banque.html", BASE + "en/banque.html"
    liens = ["./", "archives.html", "histoire.html", "langue.html", "citoyen.html", "ambassade.html", "tourisme.html", "temple.html", "recherche.html", "projet.html", pre + P["rss"]]
    nav = "\n".join(f'    <a href="{h}">{e(x)}</a>' for h, x in zip(liens, P["menu"]))
    ere = int(latest.get("ere") or 1)
    js = [x for x in arch.get("jours", []) if x.get("ere", ere) == ere]
    corps = [f'<p class="bq-slogan">{e(t["slogan"][0])}<br>{e(t["slogan"][1])}</p>']
    corps.append(corps_ouvert(js, noms, lg, pre, ere) if js else f'<p>⏳ {e(t["attente"])}</p>')
    maj = P["maj_le"].format(n=latest.get("day", "?"), d=A.date_longue(str(latest.get("date", "")), lg))
    return f"""<!doctype html>
<html lang="{lg}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="icon" href="{pre}favicon.ico" sizes="32x32">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<title>{e(t["titre"])} — Microcontrôland</title>
<meta name="description" content="{e(t["desc"])}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="La Puce Libre — Microcontrôland">
<meta property="og:title" content="{e(t["titre"])} — Microcontrôland">
<meta property="og:description" content="{e(t["desc"])}">
<link rel="alternate" hreflang="fr" href="{fr_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{fr_url}">
<link rel="alternate" type="application/rss+xml" title="La Puce Libre" href="{pre}{P["rss"]}">
<link rel="alternate" type="application/rss+xml" title="{e(autre_titre)}" hreflang="{autre_lg}" href="{pre}{autre_rss}">
<link rel="alternate" type="application/json" href="{pre}banque.json">
<link rel="stylesheet" href="{pre}style.css">
<script src="{pre}mesure.js" defer></script>
{STYLE}
</head>
<body>
<div class="wrap">
  <header class="mast">
    <div class="top"><span>{e(P["mast"][0])}</span><span>{e(t["titre"])}</span></div>
    <div class="title"><a href="./">La Puce <span>Libre</span></a></div>
    <p class="tag">{e(P["tag"])}</p>
  </header>
  <nav class="main" aria-label="Navigation">
{nav}
  </nav>

  <div class="prose">
    <p class="compte">{e(t["haut"])}</p>
    <h1>{e(t["titre"])}</h1>
    <p class="chapo">{e(t["chapo"])}</p>
    {"".join(corps)}
    <p><small>{e(t["pied"])}</small></p>
    <p><small>{e(maj)}</small></p>
  </div>

  <footer class="site">
    <span><a href="./">{e(P["retour"])}</a></span>
    <span><a href="{'en/' if lg == 'fr' else '../'}banque.html">{e(autre_nom)}</a></span>
    <span><a href="mentions.html">{e(P["mentions"])}</a></span>
  </footer>
</div>
{'<script>window.MCL_BASE = "../";</script>' if lg == "en" else ""}
<script src="{pre}reglages.js"></script>
<script src="{pre}commun.js"></script>
<script src="{pre}lang.js"></script>
</body>
</html>
"""


# ---------------------------------------------------------------- programme

def lire_noms(racine):
    d = A.lire(racine / "data" / "citoyens.json", {}) if (racine / "data" / "citoyens.json").exists() else {}
    noms = {}
    for c in d.get("citoyens") or []:
        if isinstance(c, list) and len(c) > 1:
            noms[c[0]] = c[1]
    return noms


def mettre_a_jour(racine, source, attendre=0):
    chemin = racine / "banque.json"
    arch = A.lire(chemin, None) if chemin.exists() else None
    arch = arch or {"format": 1, "jours": [], "vus": []}
    jours = arch["jours"]
    vus = arch.setdefault("vus", [])     # bruts déjà lus (avec ou sans banque) : jamais relus
    latest = A.lire(racine / "data" / "latest.json", {})
    noms = lire_noms(racine)
    ere = int(latest.get("ere") or 1)
    fin = time.time() + attendre
    while True:
        fichiers = [f for f in A.manifeste(source, ere) if f.get("fichier")]
        if not attendre or latest.get("date") in {f.get("date") for f in fichiers} or time.time() > fin:
            break
        print("Fichier brut du soir pas encore publié : nouvel essai dans 60 s")
        time.sleep(60)
    fichiers = sorted((f for f in fichiers if "/quotidien/" in f.get("fichier", "")), key=lambda x: x.get("date") or "")
    # Seuls les bruts du firmware 0.12.1 et suivants peuvent contenir la Banque : les plus anciens ne sont jamais téléchargés.
    def recent(f):
        try:
            v = tuple(int(x) for x in str(f.get("firmware") or "0").split("."))
        except ValueError:
            return True
        return v >= (0, 12, 1)
    derniere = max((j["date"] for j in jours if j.get("ere") == ere), default="")
    deja = set(vus)
    ajoutes = 0
    for f in fichiers:
        if f["fichier"] in deja or f.get("date", "") <= derniere or not recent(f):
            continue
        try:
            octets = A.charger(source, f["fichier"])
            if f.get("sha256") and hashlib.sha256(octets).hexdigest() != f["sha256"]:
                raise ValueError("empreinte différente du manifeste")
            brut = json.loads(octets)
        except Exception as err:
            print(f"Illisible : {f.get('fichier')} ({err}) ; nouvel essai au prochain passage", file=sys.stderr)
            break    # on n'expose jamais un soir avant le précédent
        vus.append(f["fichier"])
        ajoutes += 1
        ent = chiffres(brut)
        if ent is None:
            continue     # la Banque n'existe pas encore ce soir-là (audit des déblocages)
        ent["ere"] = ere
        ent["source"] = f["fichier"]
        ent["sha256"] = hashlib.sha256(octets).hexdigest()
        jours.append(ent)
    if ajoutes:
        chemin.write_text(json.dumps(arch, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    (racine / "banque.html").write_text(page(arch, latest, noms, "fr"), encoding="utf-8")
    (racine / "en").mkdir(exist_ok=True)
    (racine / "en" / "banque.html").write_text(page(arch, latest, noms, "en"), encoding="utf-8")
    n = len([j for j in jours if j.get("ere") == ere])
    print(f"banque : {ajoutes} brut(s) lu(s), {n} soir(s) de Banque dans l'ère {ere}" + ("" if n else " (pas encore née)"))
    return ajoutes


def main():
    global A
    args = sys.argv[1:]
    racine = Path(args[0] if args and not args[0].startswith("--") else ".")
    source = args[args.index("--source") + 1] if "--source" in args else SOURCE
    attendre = int(args[args.index("--attendre") + 1]) if "--attendre" in args else 0
    if not source.startswith("http") and not source.endswith("/"):
        source += "/"
    A = module(racine, "atelier")
    mettre_a_jour(racine, source, attendre)


if __name__ == "__main__":
    main()

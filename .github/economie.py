"""Microcontrôland : les pages de l'économie de l'État (site du journal), en français et en anglais.

  · tresor.html  « Trésor public » / « Public Treasury »   (né avec l'impôt, 0.12.1)
  · banque.html  « Banque centrale » / « Central Bank »    (né avec la Banque)
  · agence.html  « Agence pour l'emploi » / « Job Agency » (né avec l'Agence)

Demande de Bran (31/12/2026) : un onglet par institution dans le menu Institutions (groupe « Économie »), avec les
statistiques de leurs actions ; chaque onglet apparaît seul le soir où l'institution naît dans le pays (audit des
déblocages : jamais avant). Facette satirique ; chiffres exacts, tous lus dans le seul fichier brut publié chaque soir
dans le dépôt microcontroland-data (SHA-256 vérifié avec le manifeste). Aucun chiffre n'est inventé.

Ce que la passerelle publie (firmware 0.12.1 et suivants) :
  · evenements[] de type « u » : ouverture d'une nouveauté (sous 14 impôt, 15 subventions, 16 embargo et blocus,
    17 contrebande, 18 corruption, 19 Banque, 20 Agence, 21 revenu minimum, 22 loterie) ;
  · etat.tauxImpot, etat.caisses, etat.jour {impot, blocus, subvention, revenuMinimum, billets, imprime, …},
    etat.subventionA ; etat.banque {gouverneur, mode, niveauPrix, masse} ; etat.agence (matrice 6 × 6 du jour) ;
  · evenements[] « T » (taux), « Y » (subvention), « E » (embargo, blocus), « M » (revenu minimum), « B » (Banque),
    « J » (Agence).
Ce qui n'est JAMAIS affiché : les sommes détournées (champ « detourne »). L'enquête est l'affaire du journal.

Ce que le script écrit :
  · economie.json      archive, un soir par entrée et par institution, jamais réécrite ;
  · ouvertures.json    date de naissance de chaque institution (null avant) : lu par commun.js (menu) et chantiers.py ;
  · tresor.html, banque.html, agence.html et leurs copies dans en/.
Une institution pas encore née : sa page dit seulement « en attente d'évolution de la civilisation », et rien n'est
calculé. Historique vide, banque qui n'imprime rien, agence sans poste vacant : cas prévus.
Unités : le Trésor compte en unités de revenu (celles du fichier brut) ; le journal les convertit en octets au cours du
jour. L'octet n'a aucune valeur réelle. La passerelle ne change pas. Licence MIT. Version 1.0, 31 décembre 2026
(firmware 0.12.3). Remplace .github/banque.py (même page Banque, mêmes règles).

  python3 .github/economie.py <racine du site> [--source <dépôt de données ou URL>] [--attendre <secondes>]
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
F = {"impot": 14, "subvention": 15, "embargo": 16, "contrebande": 17, "corruption": 18, "banque": 19, "agence": 20,
     "revenuMinimum": 21, "loterie": 22}
INSTITUTIONS = {"tresor": "impot", "banque": "banque", "agence": "agence"}   # page → nouveauté qui la fait naître
COMMUNIQUES_VISIBLES = 30

A = None   # module atelier.py : même lecture des données, mêmes en-têtes (chargé dans main)


def module(racine, nom):
    spec = importlib.util.spec_from_file_location(nom, racine / ".github" / f"{nom}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def e(x):
    return A.e(x)


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- les chiffres d'un soir

def nouveautes_du_soir(brut):
    """Numéros des nouveautés ouvertes ce soir-là (faits « u »), plus celles que le brut trahit par un champ."""
    s = {ev.get("sous") for ev in brut.get("evenements") or [] if isinstance(ev, dict) and ev.get("type") == "u"}
    etat = brut.get("etat") if isinstance(brut.get("etat"), dict) else None
    if etat is not None:
        s.add(F["impot"])
        if "contrebande" in etat:
            s.add(F["contrebande"])
        if "affaire" in etat:
            s.add(F["corruption"])
        if isinstance(etat.get("banque"), dict):
            s.add(F["banque"])
        if "agence" in etat:
            s.add(F["agence"])
        if "revenuMinimumEnVigueur" in etat:
            s.add(F["revenuMinimum"])
        if "loterie" in etat:
            s.add(F["loterie"])
    return {x for x in s if isinstance(x, int)}


def communiques(brut, types):
    out = []
    for ev in brut.get("evenements") or []:
        if isinstance(ev, dict) and ev.get("type") in types:
            t = ev.get("texte") or {}
            out.append({"type": ev.get("type"), "sous": ev.get("sous"), "heure": ev.get("heure"), "fr": t.get("fr"), "en": t.get("en")})
    return out


def entete(brut):
    return {"date": brut.get("date"), "jourEre": brut.get("jourEre"), "edition": brut.get("edition"), "firmware": brut.get("firmware")}


def soir_tresor(brut):
    etat = brut.get("etat")
    if not isinstance(etat, dict):
        return None
    jour = etat.get("jour") if isinstance(etat.get("jour"), dict) else None
    ent = entete(brut)
    ent.update({
        "taux": num(etat.get("tauxImpot")), "caisses": num(etat.get("caisses")),
        # « detourne » n'est jamais recopié : l'enquête est l'affaire du journal.
        "jour": {k: num(jour.get(k)) for k in ("impot", "blocus", "subvention", "revenuMinimum", "billets", "imprime")} if jour else None,
        "subventionA": etat.get("subventionA"),
        "president": bool((brut.get("pays") or {}).get("president")),
        # « E » : seulement les blocus (sous 1), qui remplissent les caisses ; les embargos ont leur place dans le journal.
        "communiques": [c for c in communiques(brut, "TYEM") if c["type"] != "E" or c["sous"] == 1],
    })
    return ent


def soir_banque(brut):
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
    ent = entete(brut)
    ent.update({
        "gouverneur": gid, "regionGouverneur": region,
        "mode": "aux ordres" if b.get("mode") == "aux ordres" else "independant",
        "niveauPrix": num(b.get("niveauPrix")), "masse": num(b.get("masse")),
        "imprime": num(jour.get("imprime")) if jour else None,
        "caisses": num(etat.get("caisses")),
        "communiques": communiques(brut, "B"),
    })
    return ent


def soir_agence(brut):
    etat = brut.get("etat") or {}
    if "agence" not in etat:
        return None
    m = etat.get("agence")
    ok = isinstance(m, list) and len(m) == 6 and all(isinstance(r, list) and len(r) == 6 for r in m)
    ent = entete(brut)
    ent.update({"matrice": [[int(x or 0) for x in r] for r in m] if ok else None, "communiques": communiques(brut, "J")})
    return ent


SOIR = {"tresor": soir_tresor, "banque": soir_banque, "agence": soir_agence}


# ---------------------------------------------------------------- textes

T = {
    "fr": {
        "attente": "{n} n'existe pas encore. En attente d'évolution de la civilisation.",
        "soir": "Situation au soir du {d}, édition n° {n}.",
        "question": "Question au lecteur", "regles_h": "Comment ça marche", "com_vide": "Aucun communiqué pour l'instant.",
        "verifier": "Vérifier : {brut} du soir et {arch} (tous les soirs).", "brut": "le fichier brut",
        "pied": "Chiffres lus dans le fichier brut de chaque soir. Les sommes « du jour » vont de minuit à l'édition de 20 h, comme dans le journal. Aucun chiffre n'est retouché.",
        "u": "u.", "pct": " %", "jours": "j",
        "tresor": {
            "titre": "Trésor public", "le": "Le Trésor public", "haut": "Institutions · Économie",
            "slogan": ("L'impôt, chaque heure.", "La générosité, à midi, si le palais s'en souvient."),
            "chapo": "Le Trésor public de Microcontrôland encaisse l'impôt et paie ce que le palais décide de donner. "
                     "Il compte en unités de revenu : le journal les convertit en octets au cours du jour.",
            "desc": "Le Trésor public de Microcontrôland : taux de l'impôt, caisses de l'État, recettes et dépenses, calculés chaque soir à partir des données brutes publiées.",
            "tuiles": {"taux": "taux de l'impôt ce soir", "caisses": "dans les caisses (u.)",
                       "impot": "impôt encaissé aujourd'hui (u.)", "depense": "reversé aujourd'hui (u.)"},
            "sub": "Subvention en cours : la région {r}.", "sub_non": "Aucune subvention en cours.",
            "sans_pres": "Pas de président ce soir : pas d'impôt, caisses gelées.",
            "g_caisses": ("Les caisses de l'État", "Ce qu'il reste dans les caisses chaque soir, en unités de revenu."),
            "g_flux": ("Ce qui entre, ce qui sort", "Chaque jour, de minuit à 20 h : au-dessus, ce que l'État encaisse ; en dessous, ce qu'il reverse."),
            "g_taux": ("Le taux de l'impôt", "Taux fixé chaque jour à midi, en %."),
            "postes": {"impot": "impôt", "blocus": "blocus", "imprime": "imprimé par la Banque", "subvention": "subventions", "revenuMinimum": "revenu minimum"},
            "rien_depense": "Rien reversé depuis la naissance du Trésor. Les caisses se remplissent ; les régions attendent.",
            "com_h": "Les décisions du palais",
            "regles": [
                "Chaque heure, l'État prend une part du revenu de chaque région. Le taux est fixé chaque jour à midi : environ 5 % pour un président juste, jusqu'à 20 % pour un président injuste, 5 points de plus quand les caisses sont vides, toujours entre 5 et 25 %.",
                "Sans président, pas d'impôt : les caisses sont gelées jusqu'au prochain.",
                "Chaque jour à midi, le palais peut reverser une part des caisses à une région : d'abord la plus ancienne en grève, sinon la plus pauvre si elle est bien sous la moyenne. Plus le président est juste, plus il donne.",
                ("Une région sous blocus ne touche que 70 % de sa part : le reste entre dans les caisses.", "embargo"),
                ("Les octets que la Banque centrale imprime entrent aussi dans les caisses, quand elle est aux ordres.", "banque"),
                ("Quand le revenu minimum est en vigueur, les caisses complètent la demi-part des sans-emploi.", "revenuMinimum"),
            ],
            "q": "Un impôt bas fait-il un président juste, ou seulement un président qui n'a besoin de rien ?",
        },
        "banque": {
            "titre": "Banque centrale", "le": "La Banque centrale", "haut": "Institutions · Économie",
            "slogan": ("Elle imprime quand on le lui demande.", "Elle refuse quand on ne lui demande rien."),
            "chapo": "La Banque centrale de Microcontrôland gère l'octet national. Son gouverneur est un citoyen tiré au sort. "
                     "Il n'a aucun pouvoir, et il le dit. Tout dépend de l'humeur du palais.",
            "desc": "La Banque centrale de Microcontrôland : son gouverneur sans pouvoir, ce qu'elle imprime et ce que vaut l'octet, calculés chaque soir à partir des données brutes publiées.",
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
            "leg_imp": "% imprimé", "leg_indep": "indépendante", "leg_ordres": "aux ordres",
            "com_h": "Les communiqués du gouverneur",
            "com_vide": "Aucun communiqué pour l'instant. Le gouverneur attend qu'on lui demande quelque chose, ce qui n'arrive que si les caisses sont vides.",
            "regles": [
                "Le gouverneur est un citoyen sans fonction, tiré au sort le soir de la naissance de la Banque. Il ne décide rien.",
                "Si le président réprime fort (plus de la moitié de l'échelle), la Banque est aux ordres. Sinon, elle est indépendante. Le mode est revu chaque jour à midi.",
                "Aux ordres : quand les caisses de l'État ne suffisent pas à payer une subvention ou le revenu minimum, la Banque imprime ce qui manque, au plus 5 % de la masse monétaire par jour. Les prix montent d'autant, et l'octet vaut un peu moins.",
                "Indépendante : elle refuse d'imprimer. La dépense attend des jours meilleurs.",
                "La masse monétaire est le revenu national d'une journée (moyenne glissante). La Banque imprime, elle ne détruit jamais. L'octet n'a aucune valeur réelle.",
            ],
            "q": "Une banque indépendante protège-t-elle l'octet, ou seulement le gouverneur ?",
        },
        "agence": {
            "titre": "Agence pour l'emploi", "le": "L'Agence pour l'emploi", "haut": "Institutions · Économie",
            "slogan": ("Le travail est de l'autre côté du pont.", "Le pont, lui, était déjà là."),
            "chapo": "L'Agence pour l'emploi de Microcontrôland envoie les sans-emploi là où une région a plus de postes que d'habitants. "
                     "Elle ne crée aucun poste : elle traverse des ponts.",
            "desc": "L'Agence pour l'emploi de Microcontrôland : les travailleurs placés d'une région à l'autre, calculés chaque soir à partir des données brutes publiées.",
            "tuiles": {"jour": "placements aujourd'hui", "total": "placements relevés depuis la naissance", "jours": "jours d'existence", "vides": "jours sans poste vacant"},
            "g_jour": ("Les placements de chaque jour", "Un travailleur placé pendant une heure compte pour un placement."),
            "routes_h": "Les ponts les plus fréquentés", "routes_vide": "Aucun placement pour l'instant : aucune région n'a de postes en trop.",
            "route": "{a} → {b}", "bilan_h": "Arrivées et départs par région", "arr": "arrivées", "dep": "départs",
            "com_h": "Les communiqués de l'Agence",
            "regles": [
                "Une région dont l'octet vaut cher offre plus de postes qu'elle n'a d'habitants : ces postes en trop sont vacants.",
                "Chaque heure, l'Agence y envoie des sans-emploi des autres régions, en commençant par celle qui en a le plus, deux travailleurs par région au plus.",
                "Un placement dure une heure : l'heure suivante, l'Agence recommence. Elle ne crée aucun poste.",
            ],
            "q": "Si le travail traverse le pont chaque heure, qui habite vraiment où ?",
        },
    },
    "en": {
        "attente": "{n} does not exist yet. Awaiting the evolution of civilisation.",
        "soir": "As of the evening of {d}, issue no. {n}.",
        "question": "Question for the reader", "regles_h": "How it works", "com_vide": "No statement yet.",
        "verifier": "Check: tonight's {brut} and {arch} (every evening).", "brut": "raw file",
        "pied": "Figures read from each evening's raw file. Daily amounts run from midnight to the 8 pm issue, as in the paper. No figure is altered.",
        "u": "u.", "pct": "%", "jours": "d",
        "tresor": {
            "titre": "Public Treasury", "le": "The Public Treasury", "haut": "Institutions · Economy",
            "slogan": ("Tax, every hour.", "Generosity, at noon, if the palace remembers."),
            "chapo": "The Public Treasury of Microcontrôland collects tax and pays out whatever the palace decides to give. "
                     "It counts in income units; the paper converts them into bytes at the day's rate.",
            "desc": "The Public Treasury of Microcontrôland: tax rate, State coffers, income and spending, computed every evening from the published raw data.",
            "tuiles": {"taux": "tax rate tonight", "caisses": "in the coffers (u.)",
                       "impot": "tax collected today (u.)", "depense": "paid out today (u.)"},
            "sub": "Current subsidy: the {r} region.", "sub_non": "No subsidy at present.",
            "sans_pres": "No president tonight: no tax, coffers frozen.",
            "g_caisses": ("The State coffers", "What is left in the coffers each evening, in income units."),
            "g_flux": ("What comes in, what goes out", "Each day, midnight to 8 pm: above the line, what the State collects; below it, what it pays out."),
            "g_taux": ("The tax rate", "Rate set every day at noon, in %."),
            "postes": {"impot": "tax", "blocus": "blockade", "imprime": "printed by the Bank", "subvention": "subsidies", "revenuMinimum": "minimum income"},
            "rien_depense": "Nothing paid out since the Treasury was born. The coffers fill up; the regions wait.",
            "com_h": "The palace's decisions",
            "regles": [
                "Every hour, the State takes a share of each region's income. The rate is set every day at noon: about 5% under a fair president, up to 20% under an unfair one, 5 points more when the coffers are empty, always between 5 and 25%.",
                "With no president there is no tax: the coffers are frozen until the next one.",
                "Every day at noon, the palace may hand part of the coffers to one region: first the one longest on strike, otherwise the poorest if it is well below average. The fairer the president, the more it gives.",
                ("A region under blockade receives only 70% of its share: the rest goes into the coffers.", "embargo"),
                ("Bytes printed by the Central Bank also go into the coffers, when it takes orders.", "banque"),
                ("When the minimum income is in force, the coffers top up the jobless's half share.", "revenuMinimum"),
            ],
            "q": "Does low tax make a president fair, or merely one who needs nothing?",
        },
        "banque": {
            "titre": "Central Bank", "le": "The Central Bank", "haut": "Institutions · Economy",
            "slogan": ("It prints when asked.", "It refuses when nobody asks."),
            "chapo": "The Central Bank of Microcontrôland looks after the national byte. Its governor is a citizen chosen by lot. "
                     "The governor has no power, and says so. Everything depends on the palace's mood.",
            "desc": "The Central Bank of Microcontrôland: its powerless governor, what it prints and what the byte is worth, computed every evening from the published raw data.",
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
            "leg_imp": "% printed", "leg_indep": "independent", "leg_ordres": "taking orders",
            "com_h": "The governor's statements",
            "com_vide": "No statement yet. The governor is waiting to be asked for something, which only happens when the coffers are empty.",
            "regles": [
                "The governor is a citizen with no other office, chosen by lot on the evening the Bank was born, who decides nothing.",
                "If the president is highly repressive (more than half-way up the scale), the Bank takes orders. Otherwise it is independent. The mode is reviewed every day at noon.",
                "Taking orders: when the State's coffers cannot cover a subsidy or the minimum income, the Bank prints the shortfall, up to 5% of the money supply a day. Prices rise accordingly, and the byte is worth a little less.",
                "Independent: it refuses to print. The spending waits for better days.",
                "The money supply is one day of national income (a moving average). The Bank prints; it never destroys. The byte has no real value.",
            ],
            "q": "Does an independent bank protect the byte, or only the governor?",
        },
        "agence": {
            "titre": "Job Agency", "le": "The Job Agency", "haut": "Institutions · Economy",
            "slogan": ("The work is on the other side of the bridge.", "The bridge, it should be said, was there all along."),
            "chapo": "Microcontrôland's Job Agency sends the jobless wherever a region has more jobs than inhabitants. "
                     "It creates no jobs: it crosses bridges.",
            "desc": "Microcontrôland's Job Agency: workers placed from one region to another, computed every evening from the published raw data.",
            "tuiles": {"jour": "placements today", "total": "placements recorded since birth", "jours": "days in existence", "vides": "days with no vacancy"},
            "g_jour": ("Placements each day", "One worker placed for one hour counts as one placement."),
            "routes_h": "The busiest bridges", "routes_vide": "No placement yet: no region has jobs to spare.",
            "route": "{a} → {b}", "bilan_h": "Arrivals and departures by region", "arr": "arrivals", "dep": "departures",
            "com_h": "The Agency's statements",
            "regles": [
                "A region whose byte is worth a lot offers more jobs than it has inhabitants: those extra jobs are vacant.",
                "Every hour, the Agency sends jobless workers there from the other regions, starting with the one that has the most, two workers per region at most.",
                "A placement lasts one hour: the next hour, the Agency starts again. It creates no jobs.",
            ],
            "q": "If work crosses the bridge every hour, who really lives where?",
        },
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
.bq-carte line.ax{stroke:var(--rule)}.bq-carte line.zero{stroke:var(--ink);stroke-width:1}
.bq-ligne{stroke:var(--warn);fill:none;stroke-width:2.2}.bq-point{fill:var(--warn)}
.bq-barre,.k0{fill:var(--warn);background:var(--warn)}.bq-indep{fill:var(--neutral);opacity:.45}.bq-ordres{fill:var(--down)}
.k1{fill:var(--mask);background:var(--mask)}.k2{fill:var(--neutral);background:var(--neutral)}.k3{fill:var(--down);background:var(--down)}.k4{fill:var(--up);background:var(--up)}
.bq-leg{display:flex;flex-wrap:wrap;gap:6px 16px;font:12.5px var(--f-data);color:var(--muted);margin:4px 0}
.bq-leg i{display:inline-block;width:11px;height:11px;margin-right:5px;vertical-align:-1px}
.bq-com{list-style:none;padding:0;margin:0}
.bq-com li{border-bottom:1px dotted var(--rule);padding:6px 0}
.bq-com small{color:var(--muted);font-family:var(--f-data)}
.bq-q{font-style:italic}
.bq-table{border-collapse:collapse;width:100%;font:13px var(--f-data)}
.bq-table td,.bq-table th{border-bottom:1px dotted var(--rule);padding:5px 6px;text-align:left}
.bq-table td.n,.bq-table th.n{text-align:right}
</style>"""


# ---------------------------------------------------------------- petits graphiques SVG (sans bibliothèque)

def nombre(v, lg, d=1):
    s = f"{v:,.{d}f}" if d else f"{v:,.0f}"
    if d:
        s = s.rstrip("0").rstrip(".")
    return s.replace(",", "\u202f").replace(".", ",") if lg == "fr" else s


def date_courte(iso, lg):
    try:
        a, m, j = (int(x) for x in iso.split("-"))
    except (ValueError, AttributeError):
        return iso or ""
    return f"{j}/{m}" if lg == "fr" else f"{j} {A.MOIS['en'][m - 1][:3]}"


def etiquettes(xs, xpos, y):
    n, out = len(xs), []
    for i in sorted({0, n - 1, n // 2}):
        if 0 <= i < n:
            ancre = "start" if i == 0 and n > 1 else ("end" if i == n - 1 and n > 1 else "middle")
            out.append(f'<text x="{xpos(i, ancre):.1f}" y="{y}" text-anchor="{ancre}" class="mu">{e(xs[i])}</text>')
    return out


def echelle(maxi):
    """Un maximum rond au-dessus de maxi (1, 2, 5 × 10^n)."""
    if maxi <= 0:
        return 1.0
    p = 1.0
    while p * 10 < maxi:
        p *= 10
    while p > maxi * 10:
        p /= 10
    for k in (1, 2, 5, 10):
        if k * p >= maxi:
            return k * p
    return 10 * p


def courbe(xs, vals, lg, mini=None, maxi=None, largeur=520):
    H, bas, haut, gauche = 200, 170, 12, 46
    n = len(xs)
    connus = [v for v in vals if v is not None] or [0.0]
    lo = min(connus) if mini is None else mini
    hi = echelle(max(connus)) if maxi is None else maxi
    if hi <= lo:
        hi = lo + 1
    def X(i):
        return gauche + (largeur - gauche - 10) * (i / (n - 1) if n > 1 else 0.5)
    def Y(v):
        return bas - (bas - haut) * (v - lo) / (hi - lo)
    out = []
    for p in (lo, (lo + hi) / 2, hi):
        out.append(f'<line class="ax" x1="{gauche}" y1="{Y(p):.1f}" x2="{largeur - 10}" y2="{Y(p):.1f}"/><text x="0" y="{Y(p) + 4:.1f}" class="mu">{nombre(p, lg)}</text>')
    pts = " ".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in enumerate(vals) if v is not None)
    if pts:
        out.append(f'<polyline class="bq-ligne" points="{pts}"/>')
    if vals and vals[-1] is not None:
        out.append(f'<circle class="bq-point" cx="{X(n - 1):.1f}" cy="{Y(vals[-1]):.1f}" r="3.5"/>')
    out += etiquettes(xs, lambda i, a: X(i), bas + 20)
    return f'<svg viewBox="0 0 {largeur} {H}" role="img">{"".join(out)}</svg>'


def barres_signees(xs, haut_series, bas_series, lg, largeur=520):
    """Barres empilées : au-dessus de zéro les séries de haut_series, en dessous celles de bas_series.
    Chaque série = (classe, valeurs) ; None = pas de mesure ce jour-là."""
    H, y0, ht, gauche = 230, 110, 96, 46
    n = len(xs)
    def somme(series, i):
        return sum((v[i] or 0) for _, v in series)
    m = max([somme(haut_series, i) for i in range(n)] + [somme(bas_series, i) for i in range(n)] + [0.0])
    m = echelle(m) if m > 0 else 1.0
    pas = (largeur - gauche - 10) / max(n, 1)
    l = max(1.0, pas * 0.7)
    out = [f'<line class="ax" x1="{gauche}" y1="{y0 - ht}" x2="{largeur - 10}" y2="{y0 - ht}"/><text x="0" y="{y0 - ht + 4}" class="mu">{nombre(m, lg)}</text>',
           f'<line class="ax" x1="{gauche}" y1="{y0 + ht}" x2="{largeur - 10}" y2="{y0 + ht}"/><text x="0" y="{y0 + ht + 4}" class="mu">−{nombre(m, lg)}</text>']
    for i in range(n):
        x = gauche + i * pas + (pas - l) / 2
        for series, sens in ((haut_series, -1), (bas_series, 1)):
            cumul = 0.0
            for cls, v in series:
                if v[i]:
                    h = ht * v[i] / m
                    y = y0 - cumul - h if sens < 0 else y0 + cumul
                    out.append(f'<rect class="{cls}" x="{x:.1f}" y="{y:.1f}" width="{l:.1f}" height="{h:.1f}"><title>{e(xs[i])} : {nombre(v[i], lg)}</title></rect>')
                    cumul += h
    out.append(f'<line class="zero" x1="{gauche}" y1="{y0}" x2="{largeur - 10}" y2="{y0}"/><text x="0" y="{y0 + 4}" class="mu">0</text>')
    out += etiquettes(xs, lambda i, a: gauche + (i if a == "start" else i + 1 if a == "end" else i + 0.5) * pas, y0 + ht + 22)
    return f'<svg viewBox="0 0 {largeur} {H}" role="img">{"".join(out)}</svg>'


def barres(xs, vals, lg, modes=None, unite="", largeur=520):
    """Barres simples (0 = pas de barre, None = pas de mesure) ; si modes est donné, bande du mode de la Banque dessous."""
    H, bas, haut, gauche = (214 if modes else 200), 160, 12, 46
    n = len(xs)
    m = max([v for v in vals if v] + [0.0])
    m = echelle(m) if m > 0 else 1.0
    pas = (largeur - gauche - 10) / max(n, 1)
    l = max(1.0, pas * 0.7)
    out = []
    for p in (0, m / 2, m):
        y = bas - (bas - haut) * p / m
        out.append(f'<line class="ax" x1="{gauche}" y1="{y:.1f}" x2="{largeur - 10}" y2="{y:.1f}"/><text x="0" y="{y + 4:.1f}" class="mu">{nombre(p, lg)}{unite}</text>')
    for i, v in enumerate(vals):
        x = gauche + i * pas + (pas - l) / 2
        if v:
            h = (bas - haut) * v / m
            out.append(f'<rect class="bq-barre" x="{x:.1f}" y="{bas - h:.1f}" width="{l:.1f}" height="{h:.1f}"><title>{e(xs[i])} : {nombre(v, lg)}{unite}</title></rect>')
        if modes:
            out.append(f'<rect class="{"bq-ordres" if modes[i] == "aux ordres" else "bq-indep"}" x="{gauche + i * pas:.1f}" y="{bas + 6}" width="{pas + 0.2:.1f}" height="10"/>')
    out += etiquettes(xs, lambda i, a: gauche + (i if a == "start" else i + 1 if a == "end" else i + 0.5) * pas, bas + (36 if modes else 20))
    return f'<svg viewBox="0 0 {largeur} {H}" role="img">{"".join(out)}</svg>'


def region_nom(r, lg):
    return A.REGION_EN.get(r, r) if lg == "en" else r


def tuiles(liste):
    return '<div class="bq-tuiles">' + "".join(f'<div class="bq-tuile"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in liste) + "</div>"


def carte(id_, titre, sous, corps):
    return f'<section class="bq-carte" id="{id_}"><h2>{e(titre)}</h2>' + (f"<p>{e(sous)}</p>" if sous else "") + corps + "</section>"


def bloc_communiques(js, titre, vide, lg):
    com = [(x["date"], c) for x in js for c in x.get("communiques") or []]
    com = list(reversed(com))[:COMMUNIQUES_VISIBLES]
    if not com:
        return carte("communiques", titre, None, f"<p>{e(vide)}</p>")
    items = "".join(f'<li>{e(c.get(lg) or c.get("fr") or "")}<br><small>{e(A.date_longue(d, lg))}</small></li>' for d, c in com)
    return carte("communiques", titre, None, f'<ul class="bq-com">{items}</ul>')


def bloc_regles(t, tg, lg, ouv=None):
    """Une règle écrite (texte, nouveauté) n'est dite que si la nouveauté est ouverte (audit des déblocages)."""
    regles = [r if isinstance(r, str) else r[0] for r in tg["regles"] if isinstance(r, str) or (ouv is not None and F[r[1]] in ouv)]
    return carte("regles", t["regles_h"], None, "<ul>" + "".join(f"<li>{e(r)}</li>" for r in regles) + "</ul>"
                 f'<p class="bq-q"><b>{e(t["question"])}{" :" if lg == "fr" else ":"}</b> {e(tg["q"])}</p>')


# ---------------------------------------------------------------- les trois pages

def corps_tresor(js, ouv, lg):
    t, tg = T[lg], T[lg]["tresor"]
    j = js[-1]
    out = []
    ouvert = lambda k: F[k] in ouv
    jours = [x for x in js if x.get("jour")]
    tot_impot = sum((x["jour"].get("impot") or 0) for x in jours)
    depenses = ["subvention"] + (["revenuMinimum"] if ouvert("revenuMinimum") else [])
    tot_dep = sum((x["jour"].get(k) or 0) for x in jours for k in depenses)
    jj = j.get("jour")
    dep_jour = sum((jj.get(k) or 0) for k in depenses) if jj else None
    out.append(tuiles([
        (f'{nombre(j["taux"], lg, 0)}{t["pct"]}' if j.get("taux") is not None else "—", tg["tuiles"]["taux"]),
        (nombre(j["caisses"], lg, 0) if j.get("caisses") is not None else "—", tg["tuiles"]["caisses"]),
        (nombre(jj["impot"] or 0, lg, 0) if jj else "—", tg["tuiles"]["impot"]),
        (nombre(dep_jour, lg, 0) if dep_jour is not None else "—", tg["tuiles"]["depense"]),
    ]))
    etat = []
    if not j.get("president"):
        etat.append(tg["sans_pres"])
    if ouvert("subvention"):
        etat.append(tg["sub"].format(r=region_nom(j["subventionA"], lg)) if j.get("subventionA") else tg["sub_non"])
    if etat:
        out.append("".join(f"<p>{e(x)}</p>" for x in etat))
    xs = [date_courte(x["date"], lg) for x in js]
    ti, so = tg["g_caisses"]
    out.append(carte("caisses", ti, so, courbe(xs, [x.get("caisses") for x in js], lg, mini=0)))
    # Entrées et sorties : seulement les postes des nouveautés ouvertes (« detourne » n'est jamais montré)
    entrees = [("k0", "impot")] + ([("k1", "blocus")] if ouvert("embargo") else []) + ([("k3", "imprime")] if ouvert("banque") else [])
    sorties = [("k2", "subvention")] + ([("k4", "revenuMinimum")] if ouvert("revenuMinimum") else [])
    if not ouvert("subvention"):
        sorties = []
    val = lambda k: [((x.get("jour") or {}).get(k)) for x in js]
    ti, so = tg["g_flux"]
    leg = '<p class="bq-leg">' + "".join(f'<span><i class="{c}"></i>{e(tg["postes"][k])}</span>' for c, k in entrees + sorties) + "</p>"
    rien = f'<p>{e(tg["rien_depense"])}</p>' if sorties and tot_dep <= 0 else ""
    out.append(carte("flux", ti, so, barres_signees(xs, [(c, val(k)) for c, k in entrees], [(c, val(k)) for c, k in sorties], lg) + leg + rien))
    ti, so = tg["g_taux"]
    out.append(carte("taux", ti, so, courbe(xs, [x.get("taux") for x in js], lg, mini=0, maxi=25)))
    out.append(bloc_communiques(js, tg["com_h"], t["com_vide"], lg))
    out.append(bloc_regles(t, tg, lg, ouv))
    return "".join(out)


def pct_imprime(j):
    if j.get("imprime") is None or not j.get("masse"):
        return None
    return 100.0 * j["imprime"] / j["masse"]


def valeur_octet(j):
    p = j.get("niveauPrix")
    return 100.0 / p if p else None


def corps_banque(js, noms, lg):
    t, tg = T[lg], T[lg]["banque"]
    j = js[-1]
    out = []
    gid = j.get("gouverneur")
    nom = noms.get(gid) or (f"Citizen no. {gid}" if lg == "en" else f"Citoyen n° {gid}")
    depuis = next((x["date"] for x in js if x.get("gouverneur") == gid), js[0]["date"])
    mot, phrase = tg["mode"][j["mode"]]
    out.append(carte("gouverneur", tg["gouv_h"], None,
                     f'<p>{e(tg["gouv"].format(nom=nom, n=gid, r=region_nom(j.get("regionGouverneur") or "?", lg), d=A.date_longue(depuis, lg)))}</p>'
                     f'<p><i>{e(tg["gouv_pouvoir"])}</i></p>'
                     f'<div class="bq-mode{" ordres" if j["mode"] == "aux ordres" else ""}"><p>{e(tg["mode_h"])} <b>{e(mot)}</b></p><p>{e(phrase)}</p></div>'))
    n_ordres = sum(1 for x in js if x["mode"] == "aux ordres")
    n_imp = sum(1 for x in js if (x.get("imprime") or 0) > 0)
    val = valeur_octet(j)
    tu = tg["tuiles"]
    out.append(tuiles([(str(len(js)), tu["jours"]), (str(len(js) - n_ordres), tu["indep"]), (str(n_ordres), tu["ordres"]),
                       (str(n_imp), tu["jours_imp"]), (nombre(val, lg) if val is not None else "—", tu["valeur"])]))
    xs = [date_courte(x["date"], lg) for x in js]
    ti, so = tg["g_valeur"]
    vals = [valeur_octet(x) for x in js]
    bas = min([v for v in vals if v is not None] + [100.0])
    out.append(carte("valeur", ti, so, courbe(xs, vals, lg, mini=min(90.0, 10 * int(bas // 10)), maxi=100.0)))
    ti, so = tg["g_imprime"]
    leg = (f'<p class="bq-leg"><span><i class="k0"></i>{e(tg["leg_imp"])}</span>'
           f'<span><i style="background:var(--neutral);opacity:.45"></i>{e(tg["leg_indep"])}</span>'
           f'<span><i style="background:var(--down)"></i>{e(tg["leg_ordres"])}</span></p>')
    rien = "" if n_imp else f'<p>{e(tg["rien"])}</p>'
    out.append(carte("imprime", ti, so, barres(xs, [pct_imprime(x) for x in js], lg, modes=[x["mode"] for x in js], unite=t["pct"]) + leg + rien))
    out.append(bloc_communiques(js, tg["com_h"], tg["com_vide"], lg))
    out.append(bloc_regles(t, tg, lg))
    return "".join(out)


def corps_agence(js, lg):
    t, tg = T[lg], T[lg]["agence"]
    j = js[-1]
    out = []
    tot = lambda x: sum(map(sum, x["matrice"])) if x.get("matrice") else None
    par_jour = [tot(x) for x in js]
    connus = [v for v in par_jour if v is not None]
    tu = tg["tuiles"]
    out.append(tuiles([(str(par_jour[-1]) if par_jour[-1] is not None else "—", tu["jour"]), (str(sum(connus)), tu["total"]),
                       (str(len(js)), tu["jours"]), (str(sum(1 for v in connus if v == 0)), tu["vides"])]))
    xs = [date_courte(x["date"], lg) for x in js]
    ti, so = tg["g_jour"]
    out.append(carte("placements", ti, so, barres(xs, par_jour, lg)))
    # Les ponts : cumul depuis la naissance, du plus fréquenté au moins fréquenté
    cumul = [[0] * 6 for _ in range(6)]
    for x in js:
        for r, ligne in enumerate(x.get("matrice") or []):
            for q, v in enumerate(ligne):
                cumul[r][q] += v
    routes = sorted(((cumul[r][q], r, q) for r in range(6) for q in range(6) if cumul[r][q] > 0), reverse=True)[:8]
    if routes:
        lignes = "".join(f'<tr><td>{e(tg["route"].format(a=region_nom(REGIONS[r], lg), b=region_nom(REGIONS[q], lg)))}</td><td class="n">{v}</td></tr>' for v, r, q in routes)
        out.append(carte("ponts", tg["routes_h"], None, f'<table class="bq-table"><tbody>{lignes}</tbody></table>'))
        bilan = "".join(f'<tr><td>{e(region_nom(REGIONS[r], lg))}</td><td class="n">{sum(cumul[x][r] for x in range(6))}</td><td class="n">{sum(cumul[r])}</td></tr>' for r in range(6))
        out.append(carte("bilan", tg["bilan_h"], None, f'<table class="bq-table"><thead><tr><th></th><th class="n">{e(tg["arr"])}</th><th class="n">{e(tg["dep"])}</th></tr></thead><tbody>{bilan}</tbody></table>'))
    else:
        out.append(carte("ponts", tg["routes_h"], None, f'<p>{e(tg["routes_vide"])}</p>'))
    out.append(bloc_communiques(js, tg["com_h"], t["com_vide"], lg))
    out.append(bloc_regles(t, tg, lg))
    return "".join(out)


def page(nom, arch, latest, noms, lg):
    t, P = T[lg], A.L[lg]
    tg = t[nom]
    pre = "../" if lg == "en" else ""
    autre_lg, autre_nom, autre_rss, autre_titre = P["autre"]
    fr_url, en_url = BASE + f"{nom}.html", BASE + f"en/{nom}.html"
    liens = ["./", "archives.html", "histoire.html", "langue.html", "citoyen.html", "ambassade.html", "tourisme.html", "temple.html", "recherche.html", "projet.html", pre + P["rss"]]
    nav = "\n".join(f'    <a href="{h}">{e(x)}</a>' for h, x in zip(liens, P["menu"]))
    ere = int(latest.get("ere") or 1)
    js = [x for x in arch.get(nom, []) if x.get("ere", ere) == ere]
    ouv = {int(k) for k, v in (arch.get("nouveautes") or {}).items() if v}
    corps = [f'<p class="bq-slogan">{e(tg["slogan"][0])}<br>{e(tg["slogan"][1])}</p>']
    if not js:
        corps.append(f'<p>⏳ {e(t["attente"].format(n=tg["le"]))}</p>')
    else:
        j = js[-1]
        corps.append(f'<p class="compte">{e(t["soir"].format(d=A.date_longue(j["date"], lg), n=j.get("edition")))}</p>')
        corps.append(corps_tresor(js, ouv, lg) if nom == "tresor" else corps_banque(js, noms, lg) if nom == "banque" else corps_agence(js, lg))
        brut = f'<a href="{A.DONNEES}donnees/ere-{ere:03d}/quotidien/{e(j["date"])}.json">{e(t["brut"])}</a>'
        lien_arch = f'<a href="{pre}economie.json">economie.json</a>'
        corps.append(f'<p>{t["verifier"].format(brut=brut, arch=lien_arch)}</p>')
    maj = P["maj_le"].format(n=latest.get("day", "?"), d=A.date_longue(str(latest.get("date", "")), lg))
    return f"""<!doctype html>
<html lang="{lg}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="icon" href="{pre}favicon.ico" sizes="32x32">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<title>{e(tg["titre"])} — Microcontrôland</title>
<meta name="description" content="{e(tg["desc"])}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="La Puce Libre — Microcontrôland">
<meta property="og:title" content="{e(tg["titre"])} — Microcontrôland">
<meta property="og:description" content="{e(tg["desc"])}">
<link rel="alternate" hreflang="fr" href="{fr_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{fr_url}">
<link rel="alternate" type="application/rss+xml" title="La Puce Libre" href="{pre}{P["rss"]}">
<link rel="alternate" type="application/rss+xml" title="{e(autre_titre)}" hreflang="{autre_lg}" href="{pre}{autre_rss}">
<link rel="alternate" type="application/json" href="{pre}economie.json">
<link rel="stylesheet" href="{pre}style.css">
<script src="{pre}mesure.js" defer></script>
{STYLE}
</head>
<body>
<div class="wrap">
  <header class="mast">
    <div class="top"><span>{e(P["mast"][0])}</span><span>{e(tg["titre"])}</span></div>
    <div class="title"><a href="./">La Puce <span>Libre</span></a></div>
    <p class="tag">{e(P["tag"])}</p>
  </header>
  <nav class="main" aria-label="Navigation">
{nav}
  </nav>

  <div class="prose">
    <p class="compte">{e(tg["haut"])}</p>
    <h1>{e(tg["titre"])}</h1>
    <p class="chapo">{e(tg["chapo"])}</p>
    {"".join(corps)}
    <p><small>{e(t["pied"])}</small></p>
    <p><small>{e(maj)}</small></p>
  </div>

  <footer class="site">
    <span><a href="./">{e(P["retour"])}</a></span>
    <span><a href="{'en/' if lg == 'fr' else '../'}{nom}.html">{e(autre_nom)}</a></span>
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


def recent(f):
    """Seuls les bruts du firmware 0.12.1 et suivants peuvent contenir l'État : les plus anciens ne sont jamais téléchargés."""
    try:
        v = tuple(int(x) for x in str(f.get("firmware") or "0").split("."))
    except ValueError:
        return True
    return v >= (0, 12, 1)


def ouvertures(arch):
    """{page: date de naissance ou None}. Une page naît le soir où sa nouveauté s'ouvre (et où le brut en parle)."""
    nv = arch.get("nouveautes") or {}
    out = {}
    for page_, k in INSTITUTIONS.items():
        d = nv.get(str(F[k]))
        premier = next((x["date"] for x in arch.get(page_, [])), None)
        out[page_] = min(x for x in (d, premier) if x) if (d or premier) else None
    return out


def mettre_a_jour(racine, source, attendre=0):
    chemin = racine / "economie.json"
    arch = A.lire(chemin, None) if chemin.exists() else None
    arch = arch or {"format": 1, "vus": [], "nouveautes": {}, "tresor": [], "banque": [], "agence": []}
    for k in ("tresor", "banque", "agence"):
        arch.setdefault(k, [])
    vus = arch.setdefault("vus", [])
    nouv = arch.setdefault("nouveautes", {})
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
    deja = set(vus)
    ajoutes = 0
    for f in fichiers:
        if f["fichier"] in deja or not recent(f):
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
        empreinte = hashlib.sha256(octets).hexdigest()
        for n in nouveautes_du_soir(brut):
            d = nouv.get(str(n))
            if not d or (brut.get("date") or "") < d:
                nouv[str(n)] = brut.get("date")
        for nom, fn in SOIR.items():
            ent = fn(brut)
            if ent is None:
                continue     # l'institution n'existe pas encore ce soir-là (audit des déblocages)
            if any(x.get("date") == ent["date"] and x.get("ere") == ere for x in arch[nom]):
                continue
            ent.update({"ere": ere, "source": f["fichier"], "sha256": empreinte})
            arch[nom].append(ent)
            arch[nom].sort(key=lambda x: (x.get("ere", 0), x.get("date") or ""))
    if ajoutes:
        chemin.write_text(json.dumps(arch, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    ouv = ouvertures(arch)
    (racine / "ouvertures.json").write_text(json.dumps(ouv, ensure_ascii=False) + "\n", encoding="utf-8")
    (racine / "en").mkdir(exist_ok=True)
    for nom in SOIR:
        (racine / f"{nom}.html").write_text(page(nom, arch, latest, noms, "fr"), encoding="utf-8")
        (racine / "en" / f"{nom}.html").write_text(page(nom, arch, latest, noms, "en"), encoding="utf-8")
    print(f"economie : {ajoutes} brut(s) lu(s) ; " + ", ".join(f"{k} {len(arch[k])} soir(s)" for k in SOIR) + f" ; ouvertures {ouv}")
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

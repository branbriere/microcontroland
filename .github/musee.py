"""Microcontrôland : « Le Musée national » (FR) / « The National Museum » (EN), visite 3D et visite en texte.

Le musée est PROCÉDURAL : il n'a aucun plan dessiné à la main. Chaque soir, ce script relit les fichiers déjà
publiés sur le site (data/latest.json, galerie.json, atelier.json, sculptures.json, sculptures-soir.json,
institutions.json) et la liste des salles
possibles (musee-catalogue.json), puis écrit musee.json, musee.html et en/musee.html. La visite 3D (musee.js)
construit les salles à partir de musee.json seulement : leur nombre, leur longueur et leur hauteur suivent les
données.

Comment il s'agrandit, sans geste à la main :
  · un nouveau président → un cadre de plus dans la salle des présidents (la salle s'allonge) ;
  · un nouveau soir de l'atelier → une œuvre de plus au mur des artistes ; un nouveau mois → une nouvelle salle ;
  · une nouvelle ère dans les données → une nouvelle aile, fermée jusqu'à ce que CETTE ère atteigne l'âge de la
    Mémoire (ages.etapes[2] de data/latest.json) ; l'aile de l'ère finie est figée : recopiée telle quelle de
    l'ancien musee.json, jamais recalculée ni modifiée (comme les données publiées) ;
  · une annexe passe de « en chantier » à « ouverte » quand son institution passe « en service » dans
    institutions.json ;
  · une nouveauté future (2e portrait du président en 1b-5, dessins 8×8, musique…) = une ligne de plus dans
    musee-catalogue.json ; si son type existe déjà (« portraits », « dessins », « artistes »), aucun code à écrire.

Rien n'est inventé ni recalculé : les portraits sont ceux de la galerie, les cartels sont écrits avec les mêmes
textes que la galerie, les dessins et les critiques sont ceux de l'atelier. Une salle sans données n'apparaît pas.
Licence MIT. Version 1.0, 2 novembre 2026 (firmware 0.8 / 0.9, site seulement). Version 1.2 : salle des sculptures et
sculpteurs du soir (art secondaire, cubes 8 × 8 × 8, âge de la Mémoire ; décision de Bran du 5/11/2026).
Version 1.2.1 (7 novembre 2026) : salle de l'écriture (type « glyphes », âge de l'État civil ; lue dans ecriture.json,
glyphes et cartouches calculés par .github/ecriture.py ; demande de Bran du 6/11/2026). Le lien vers musee.js porte
le numéro de version (musee.js?v=…) : un navigateur ou un cache qui garde l'ancien musee.js ne peut plus le mélanger
avec le nouveau musee.json.

Version 1.3.0 (17 novembre 2026, décisions de Bran du 11 au 16/11/2026) : le musée devient un BUNKER sous la boîte.
Hall d'accueil (Hinton, présidents, plan en fil de fer vert, fenêtres sur le garage), puis un ascenseur qui ne fait
que descendre : un niveau par art (−1 art primaire, −2 sculpture, −3 musique, −4 écriture, −5 planétarium du cerveau,
−6 sanctuaire, en chantier). Nouvelle salle « chant » (musique primitive, lue dans chant.json, une œuvre par soir).
Chaque salle porte son « niveau » (musee-catalogue.json). Ce script ne dessine toujours rien : la visite 3D place les
salles d'un niveau en damier de cases de 10 m, en spirale autour de l'ascenseur.

Version 1.3.3 (20 novembre 2026, demande de Bran du 20/11/2026) : sous chaque portrait de la salle des présidents, la
plaque du GOUVERNEMENT de ce mandat (nom, région, dates d'entrée et de sortie de chaque ministre). Rien n'est inventé :
les entrées, limogeages et remaniements sont relus dans la chronologie des éditions publiées (data/editions/*.json,
« journee », phrases fixes du firmware, mcl_writer.h), les régions dans data/citoyens.json ; contrôle : chaque soir,
le gouvernement reconstitué doit être celui du relevé publié (etat.ministres, etat.ministresNoms). Fonction des
ministres : « honorifique » (aucun portefeuille dans le firmware à ce jour).

Version 1.4.0 (1er décembre 2026, demande de Bran du 1/12/2026, note propositions/musee-3d/musee-nouveautes-jury-archives-v1.md) :
la GALERIE DES NOUVEAUTÉS DU MOIS s'ouvre derrière le mur de GAUCHE du hall, en miroir de l'aile des présidents : les œuvres
du mois en cours, une par soir et par art, de l'art le plus récent au plus ancien (date d'ouverture de chaque art lue dans les
données : premier soir de l'atelier, des sculptures, du chant ; ouverture de l'écriture). Les étages par thème restent tels
quels (Bran, 1/12/2026 : « on garde ce qui est déjà créé ») et gardent toutes les œuvres ; le mois fini, la galerie repart à zéro. Bloc « nouveautes » de musee.json : copie des œuvres déjà calculées par les autres
salles, rien de recalculé ; il ne compte pas dans le nombre d'œuvres (ce sont les mêmes).

Version 1.4.2 (27 décembre 2026, demande de Bran du 27/12/2026) : les PORTEFEUILLES des ministres sur la plaque du
gouvernement, dès que le firmware 0.12.1 ouvre la délégation (nouveauté F_DELEGATE, édition du 7 janvier 2027 au plus tôt).
Source : le fichier brut quotidien du dépôt de données (donnees/ere-001/quotidien/AAAA-MM-JJ.json), comme l'atelier :
événements « D » (sous 0 = X devient ministre de…, sous 1 = le président reprend le portefeuille, b = 3 = tout perdu après
le scandale) et, pour le contrôle, etat.portefeuilles (masque PF_BYTES 1, PF_BRIDGES 2, PF_LUCK 4, mcl_protocol.h) à
l'heure de l'édition. Les soirs déjà lus sont gardés dans musee.json (bloc « portefeuilles ») et jamais relus. Tant que le
brut ne publie pas etat.portefeuilles, rien ne change : « honorifique ». Les mandats finis avant l'ouverture restent
honorifiques. Fonctions affichées = les trois portefeuilles du firmware (Octets publics : impôts et subventions ; Ponts :
embargo et blocus ; Chance : loterie), « ministre d'État » quand un ministre tient les trois, sinon « sans portefeuille ».

  python3 .github/musee.py <racine du site>
Retouche du 2 décembre 2026 (décision de Bran) : la phrase « les Waïnas ne sont ni vivants ni conscients » est retirée du pied de page ; elle est dite une seule fois, dans la FAQ de la page « Le projet » (projet.html#vivants).
"""
import html
import importlib.util
import json
import re
import sys
import time
import urllib.request
from datetime import date, timedelta
from pathlib import Path

VERSION = "1.4.2"
MEMOIRE = 2          # index de l'âge de la Mémoire dans ages.etapes : âge d'ouverture d'une aile (Bran, 28 oct. 2026)
BASE = "https://www.microcontroland.org/"
DONNEES = "https://donnees.microcontroland.org/"


def module(racine, nom):
    """Charge .github/<nom>.py du site : mêmes textes, mêmes portraits, mêmes dessins que les pages déjà en ligne."""
    spec = importlib.util.spec_from_file_location(nom, racine / ".github" / f"{nom}.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def lire(f, defaut):
    try:
        return json.loads(Path(f).read_text(encoding="utf-8"))
    except (ValueError, OSError) as err:
        print(f"Ignoré : {f} ({err})", file=sys.stderr)
        return defaut


def e(x):
    return html.escape(str(x), quote=True)


# ---------------------------------------------------------------- textes du musée (anglais d'abord)

T = {
    "en": {
        "titre": "The National Museum", "haut": "Era {ere}, day {jour} · built automatically from the published data",
        "chapo": "Microcontrôland's museum has no architect. Every evening a script rebuilds it from the published data: "
                 "one wing per era, one room per kind of work, one frame per president, one picture per evening of the studio. "
                 "Nothing on its walls is drawn by hand.",
        "desc": "A 3D museum of Microcontrôland, rebuilt every evening from the published data: presidents' portraits, the studio's drawings, one wing per era.",
        "entrer": "Enter the museum in 3D", "entrer_note": "Loads about 1.3 MB. Mouse and keyboard, or touch. The text tour below shows exactly the same works.",
        "texte": "Text tour", "texte_intro": "The same rooms and the same captions as the 3D tour, for visitors without JavaScript and for AI agents.",
        "nouv": "What is new this month", "nouv_txt": "Behind the left-hand wall of the hall: the works of {m}, up to the evening of {d}, one per evening and per art, from the newest art to the oldest. "
                 "Each work is also on the level of its art, which keeps them all; when the month is over, only the levels keep them.",
        "nouv_art": "{a} · since {d} · level −{v} · {k} work(s) this month",
        "nouv_dessin": "Artist of the evening: Citizen No. {id} ({r})", "nouv_sculpture": "Sculptor of the evening: Citizen No. {id} ({r})",
        "nouv_chant": "The song of the square: {u} out of {h} in unison, {f} beats", "nouv_glyphe": "Word of the evening “{m}” ({s})",
        "hall": "Entrance hall", "hall_txt": "Welcome to the National Museum of Microcontrôland. Everything shown here is computed from the published data.",
        "seul": "Visitor, you are the only one who can walk through every era. The Waïnas only ever see their own.",
        "compte": "{a} wing(s), {s} room(s), {o} work(s), rebuilt after issue no. {n} of {d}.",
        "aile": "Wing of era {ere}", "aile_fermee": "Waiting for the civilisation to evolve. This wing opens when era {ere} reaches the Age of Memory.",
        "aile_figee": "Era {ere} is over: this wing is frozen and will never change.",
        "suivante": "Wing of era {ere}", "suivante_txt": "Waiting for the civilisation to evolve.",
        "annexe_chantier": "Under construction.", "annexe_ouverte": "Open.",
        "voir": "See also: {lien}.", "verifier": "Check: {liens}.",
        "statue": "Statue of the network of President {nom}", "statue_txt": "The 81 weights of the citizen brain of the president in office, in three dimensions: 9 inputs, 6 hidden neurons, 3 outputs. "
                  "Green = positive connection, amber = negative; the thicker, the stronger. The brain that governs (75 weights) is not published yet.",
        "dessins_titre": "Evening of {d} · issue no. {n}", "dessins_txt": "{k} drawings, 20 per region. Artist of the evening: Citizen No. {a} ({r}).",
        "artiste": "{d} · Citizen No. {id} ({r}) · {c} square(s) changed",
        "pied": "The captions are a satirical convention; every date, score, weight and drawing comes from the published data.",
        "maj_le": "Page updated automatically after issue no. {n} of {d}.",
        "ferme": "The museum opens when the country reaches the Age of Memory.",
        "pas_js": "The 3D tour needs JavaScript and WebGL; the text tour below shows the same works.",
        "sculptures_titre": "Evening of {d} · issue no. {n}", "sculptures_txt": "{k} sculptures of 8 × 8 × 8 cubes, one per citizen, computed from the 81 weights of each brain (rule S1). Sculptor of the evening: Citizen No. {a} ({r}).",
        "sculpteur": "{d} · Citizen No. {id} ({r}) · {c} cube(s) moved",
        "couches": "Read as 8 layers, from the bottom (left) to the top (right); the darker the square, the bigger the cube.",
        "glyphes_titre": "Writing on {d} · issue no. {n}", "glyphes_txt": "{k} common glyphs (written the same way by at least 5 regions out of 6), out of {m} ideas written. Writing opened on {o}.",
        "abc": "The alphabet book", "frise": "The frieze of evenings", "frise_txt": "Every evening since writing opened, the word of the last hour, as most regions wrote it. Read from left to right:",
        "noms": "Names in cartouches", "noms_txt": "First names are in no lexicon, but they are made of the same sounds: one stem per syllable, inside a frame.",
        "histoire": "History of writing", "hist": "{d}: {k} common glyph(s)",
        "pres_de": "President from {a} to {b}", "pres_dep": "President since {a}",
        "niveau": {"0": "Ground floor", "1": "Level −1", "2": "Level −2", "3": "Level −3", "4": "Level −4", "5": "Level −5", "6": "Level −6"},
        "bunker": "The museum is dug beneath the box, like a bunker: the lift only goes down, one level per art. "
                  "In the 3D tour: ground floor (hall, Hinton, presidents, what is new this month), −1 primary art, −2 sculpture, −3 music, −4 writing, "
                  "−5 the brain planetarium, −6 the sanctuary (under construction).",
        "hinton": "Hinton, the ancestor", "hinton_txt": "In the middle of the hall, a green wireframe drawing of Hinton 1, the Creator's first neural network built "
                  "on a microcontroller (2026, rock, paper, scissors: 99 settings on a single board). The name is a tribute to the work of Geoffrey Hinton, "
                  "with no link to him or endorsement from him.",
        "chant_titre": "The song of the square · {k} evening(s)", "chant_txt": "Every evening each region writes words; each syllable becomes 5 beats, strike or silence (rule C1). "
                  "In the 3D tour, six drums, one per region, play the last evening's song in your browser, with no sound file.",
        "chant_soir": "{d} · issue no. {n} · {u} out of {h} in unison · {f} beats · most struck word “{m}”",
        "cerveau": "Level −5 · The brain planetarium", "cerveau_txt": "A dark room where you walk through the citizen brain of President {nom}, grown to the size of a room: "
                  "9 inputs, 6 hidden neurons, 3 outputs, its 81 published weights. Three buttons change how it works: propagation, backpropagation, reward. "
                  "Nothing done in the room ever touches the real country.",
    },
    "fr": {
        "titre": "Le Musée national", "haut": "Ère {ere}, jour {jour} · construit automatiquement à partir des données publiées",
        "chapo": "Le musée de Microcontrôland n'a pas d'architecte. Chaque soir, un script le reconstruit à partir des données publiées : "
                 "une aile par ère, une salle par genre d'œuvre, un cadre par président, un tableau par soir de l'atelier. "
                 "Rien sur ses murs n'est dessiné à la main.",
        "desc": "Un musée en 3D de Microcontrôland, reconstruit chaque soir à partir des données publiées : portraits des présidents, dessins de l'atelier, une aile par ère.",
        "entrer": "Entrer dans le musée en 3D", "entrer_note": "Environ 1,3 Mo à charger. Souris et clavier, ou doigt. La visite en texte ci-dessous montre exactement les mêmes œuvres.",
        "texte": "Visite en texte", "texte_intro": "Les mêmes salles et les mêmes cartels que la visite 3D, pour les visiteurs sans JavaScript et pour les agents IA.",
        "nouv": "Les nouveautés du mois", "nouv_txt": "Derrière le mur de gauche du hall : les œuvres de {m}, jusqu'au soir du {d}, une par soir et par art, de l'art le plus récent au plus ancien. "
                 "Chaque œuvre est aussi à l'étage de son art, qui les garde toutes ; le mois fini, seuls les étages les gardent.",
        "nouv_art": "{a} · depuis le {d} · niveau −{v} · {k} œuvre(s) ce mois-ci",
        "nouv_dessin": "Artiste du soir : citoyen n° {id} ({r})", "nouv_sculpture": "Sculpteur du soir : citoyen n° {id} ({r})",
        "nouv_chant": "Le chant de la place : {u} sur {h} à l'unisson, {f} frappes", "nouv_glyphe": "Mot du soir « {m} » ({s})",
        "hall": "Hall d'accueil", "hall_txt": "Bienvenue au Musée national de Microcontrôland. Tout ce qui est exposé ici est calculé à partir des données publiées.",
        "seul": "Visiteur, vous êtes le seul à pouvoir parcourir toutes les ères. Les Waïnas ne voient jamais que la leur.",
        "compte": "{a} aile(s), {s} salle(s), {o} œuvre(s), reconstruit après l'édition n° {n} du {d}.",
        "aile": "Aile de l'ère {ere}", "aile_fermee": "En attente d'évolution de la civilisation. Cette aile ouvre quand l'ère {ere} atteint l'âge de la Mémoire.",
        "aile_figee": "L'ère {ere} est terminée : cette aile est figée et ne changera plus.",
        "suivante": "Aile de l'ère {ere}", "suivante_txt": "En attente d'évolution de la civilisation.",
        "annexe_chantier": "En chantier.", "annexe_ouverte": "Ouverte.",
        "voir": "Voir aussi : {lien}.", "verifier": "Vérifier : {liens}.",
        "statue": "Statue du réseau du président {nom}", "statue_txt": "Les 81 poids du cerveau de citoyen du président en fonction, en trois dimensions : 9 entrées, 6 neurones cachés, 3 sorties. "
                  "Vert = connexion positive, ambre = négative ; plus c'est épais, plus c'est fort. Le cerveau qui gouverne (75 poids) n'est pas encore publié.",
        "dessins_titre": "Soir du {d} · édition n° {n}", "dessins_txt": "{k} dessins, 20 par région. Artiste du soir : citoyen n° {a} ({r}).",
        "artiste": "{d} · citoyen n° {id} ({r}) · {c} case(s) changée(s)",
        "pied": "Les cartels sont une convention satirique ; chaque date, chaque score, chaque poids et chaque dessin vient des données publiées.",
        "maj_le": "Page mise à jour automatiquement après l'édition n° {n} du {d}.",
        "ferme": "Le musée ouvre quand le pays atteint l'âge de la Mémoire.",
        "pas_js": "La visite 3D demande JavaScript et WebGL ; la visite en texte ci-dessous montre les mêmes œuvres.",
        "sculptures_titre": "Soir du {d} · édition n° {n}", "sculptures_txt": "{k} sculptures de 8 × 8 × 8 cubes, une par citoyen, calculées à partir des 81 poids de chaque cerveau (règle S1). Sculpteur du soir : citoyen n° {a} ({r}).",
        "sculpteur": "{d} · citoyen n° {id} ({r}) · {c} cube(s) déplacé(s)",
        "couches": "Lecture en 8 couches, du bas (à gauche) vers le haut (à droite) ; plus la case est foncée, plus le cube est grand.",
        "glyphes_titre": "L'écriture au {d} · édition n° {n}", "glyphes_txt": "{k} glyphes communs (écrits pareil par au moins 5 régions sur 6), sur {m} idées écrites. L'écriture s'est ouverte le {o}.",
        "abc": "L'abécédaire", "frise": "La frise des soirs", "frise_txt": "Chaque soir depuis l'ouverture de l'écriture, le mot de la dernière heure, tel que la plupart des régions l'ont écrit. Lecture de gauche à droite :",
        "noms": "Les noms en cartouche", "noms_txt": "Les prénoms ne sont dans aucun lexique, mais ils sont faits des mêmes sons : une hampe par syllabe, dans un cadre.",
        "histoire": "Histoire de l'écriture", "hist": "{d} : {k} glyphe(s) commun(s)",
        "pres_de": "Président du {a} au {b}", "pres_dep": "Président depuis le {a}",
        "niveau": {"0": "Rez-de-chaussée", "1": "Niveau −1", "2": "Niveau −2", "3": "Niveau −3", "4": "Niveau −4", "5": "Niveau −5", "6": "Niveau −6"},
        "bunker": "Le musée est creusé sous la boîte, comme un bunker : l'ascenseur ne fait que descendre, un niveau par art. "
                  "Dans la visite 3D : rez-de-chaussée (hall, Hinton, présidents, nouveautés du mois), −1 art primaire, −2 sculpture, −3 musique, −4 écriture, "
                  "−5 planétarium du cerveau, −6 sanctuaire (en chantier).",
        "hinton": "Hinton, l'ancêtre", "hinton_txt": "Au milieu du hall, Hinton 1 redessiné en fil de fer vert : le premier réseau de neurones du Créateur "
                  "monté sur un microcontrôleur (2026, pierre, feuille ou ciseaux : 99 réglages sur une seule carte). Le nom est un hommage aux travaux "
                  "de Geoffrey Hinton, sans aucun lien avec lui ni caution de sa part.",
        "chant_titre": "Le chant de la place · {k} soir(s)", "chant_txt": "Chaque soir, chaque région écrit ses mots ; chaque syllabe devient 5 temps, frappe ou silence (règle C1). "
                  "Dans la visite 3D, six tambours, un par région, jouent le chant du dernier soir dans votre navigateur, sans aucun fichier son.",
        "chant_soir": "{d} · édition n° {n} · {u} sur {h} à l'unisson · {f} frappes · mot le plus frappé « {m} »",
        "cerveau": "Niveau −5 · Planétarium du cerveau", "cerveau_txt": "Une salle noire où l'on marche au milieu du cerveau de citoyen du président {nom}, grandi à la taille "
                  "d'une pièce : 9 entrées, 6 neurones cachés, 3 sorties, ses 81 poids publiés. Trois boutons changent sa façon de travailler : propagation, "
                  "rétropropagation, récompense. Rien de ce qu'on y fait ne touche au vrai pays.",
    },
}


# ---------------------------------------------------------------- les salles, une fonction par type

def cartel_portrait(G, m, i, lg, suivant):
    """Même texte que le cartel de la galerie (galerie.py, fonction cadre), mais en champs séparés pour la 3D."""
    L = G.L[lg]
    H = L["h"]
    rg = G.REGION_EN.get(m["region"], m["region"]) if lg == "en" else m["region"]
    nom = m["nom"] or (f"No. {m['id']}" if lg == "en" else f"n° {m['id']}")
    lignes = []
    if m["debut"].get("coup"):
        lignes.append(L["coup_debut"].format(d=G.date_longue(m["debut"]["date"], lg), h=H(m["debut"]["heure"])))
    if m["elections"]:
        e0 = m["elections"][0]
        lignes.append(L["elu"].format(d=G.date_longue(e0["date"], lg), h=H(e0["heure"]), raison=L["raisons"][e0["raison"]], p=e0["pct"]))
        if len(m["elections"]) > 1:
            lignes.append(L["reelu"].format(liste=", ".join(f"{G.date_courte(x['date'], lg)} ({x['pct']}{'%' if lg == 'en' else ' %'})" for x in m["elections"][1:])))
    f = m["fin"]
    if f:
        lignes.append(L["fins"][f["genre"]].format(d=G.date_longue(f["date"], lg), h=H(f["heure"]), n=f.get("rebelles"), nom=f.get("nom_par") or f.get("par")))
        n = G.heures_entre(m["debut"], f)
        if n is not None:
            lignes.append(L["duree"].format(n=n) if n < 72 else L["duree_j"].format(j=n // 24, n=n % 24))
    info = L["cit"].format(n=m["id"], r=rg, rang=G.rang(L, i)) + (f' · {L["en_fonction"]}' if not f else "")
    p = m["portrait"]
    vide = None
    if p:
        bas = [L["technique"].format(d=G.date_longue(p["date"], lg), h=H(p["heure"]) if p["heure"] is not None else "?", t=p["tick"])]
        if m["releves"] >= 2:
            bas.append(L["fige"].format(n=m["releves"]) if m["identiques"] == m["releves"] else L["fige_non"].format(m=m["identiques"], n=m["releves"]))
    elif f and f["genre"] in ("revolte", "coup") and suivant:
        sn = suivant["nom"] or (f"No. {suivant['id']}" if lg == "en" else f"n° {suivant['id']}")
        vide = [L["censure"], L["censure_pourquoi"].format(nom=sn, quoi=L["quoi"][f["genre"]])]
        bas = [L["censure_faits_" + f["genre"]].format(nom=sn, h=G.heures_entre(f, suivant["debut"]))]
    else:
        vide = [L["vide"], L["vide_pourquoi"]]
        bas = [L["vide_sel"]]
    return {"nom": nom, "info": info, "lignes": lignes, "bas": bas, "vide": vide}


# ---------------------------------------------------------------- les gouvernements (1.3.3, Bran 20/11/2026)
# Phrases fixes du firmware (mcl_writer.h, événements 'm') telles qu'elles paraissent dans la chronologie de l'édition.
RE_GOUV = (("entre", re.compile(r"^(?:\(hier\) )?(\S+) entre au gouvernement du président (\S+)$")),
           ("limoge", re.compile(r"^(?:\(hier\) )?Le ministre (\S+) est limogé par le président (\S+)$")),
           ("remanie", re.compile(r"^(?:\(hier\) )?Remaniement : (\S+) quitte le gouvernement$")))
REGIONS = ["Mines", "Champs", "Raffineries", "Barrage", "Port", "Ville"]   # citoyens 1-20, 21-40… (fiche de référence)


def gouvernements(racine, mandats):
    """Pour chaque mandat de galerie.json, la liste de ses ministres, lue dans les éditions publiées (jamais modifiées)."""
    racine = Path(racine)
    noms = {}
    for c in (lire(racine / "data" / "citoyens.json", {}) or {}).get("citoyens", []):
        noms[c[1]] = c[0]
    eds = []
    for f in (racine / "data" / "editions").glob("*.json"):
        d = lire(f, None)
        if isinstance(d, dict) and d.get("date"):
            eds.append(d)
    eds.sort(key=lambda d: d["date"])
    evts, vus = [], set()
    for d in eds:
        try:
            jour = date.fromisoformat(d["date"])
        except ValueError:
            continue
        chrono = d.get("journee") or []
        marque = any("veille" in x for x in chrono)   # les premières éditions n'avaient pas le drapeau « veille » : après 20 h = la veille
        for x in chrono:
            h, t = x.get("heure"), (x.get("texte") or {}).get("fr", "")
            if not isinstance(h, int):
                continue
            j = (jour - timedelta(days=1) if (x.get("veille") if marque else h > 20) else jour).isoformat()
            for genre, rx in RE_GOUV:
                m = rx.match(t)
                if m and (genre, m.group(1), j, h) not in vus:
                    vus.add((genre, m.group(1), j, h))
                    evts.append({"genre": genre, "nom": m.group(1), "date": j, "heure": h})
        for m in (d.get("etat") or {}).get("ministresNoms") or []:
            noms.setdefault(m.get("nom"), m.get("id"))
    evts.sort(key=lambda x: (x["date"], x["heure"]))
    ids = [m["id"] for m in mandats]
    tout = []
    for i, m in enumerate(mandats):
        deb = (m["debut"]["date"], m["debut"]["heure"] or 0)
        fin = (m["fin"]["date"], m["fin"]["heure"] or 0) if m.get("fin") else None
        actifs, liste = {}, []
        for x in evts:
            k = (x["date"], x["heure"])
            if k < deb or (fin and k >= fin):
                continue
            if x["genre"] == "entre":
                cid = noms.get(x["nom"])
                r = {"id": cid, "nom": x["nom"], "region": REGIONS[(cid - 1) // 20] if isinstance(cid, int) and 1 <= cid <= 120 else None,
                     "debut": {"date": x["date"], "heure": x["heure"]}, "fin": None}
                actifs[x["nom"]] = r
                liste.append(r)
            elif x["nom"] in actifs:
                actifs.pop(x["nom"])["fin"] = {"date": x["date"], "heure": x["heure"], "genre": x["genre"]}
        for r in actifs.values():   # un nouveau président repart sans ministre (setLeader, mcl_country.cpp) : le gouvernement finit avec le mandat
            if fin:
                r["fin"] = {"date": m["fin"]["date"], "heure": m["fin"]["heure"], "genre": "mandat_" + m["fin"]["genre"]}
        for r in liste:
            r["ancien_president"] = r["id"] in ids[:i]
            r["futur_president"] = r["id"] in ids[i + 1:]
            r["deja_sous"] = [mandats[k]["nom"] for k in range(i) if any(x["id"] == r["id"] for x in tout[k])]
        tout.append(liste)
    return tout


# ---------------------------------------------------------------- les portefeuilles (1.4.2, Bran 27/12/2026)
SOURCE_BRUT = "https://raw.githubusercontent.com/branbriere/microcontroland-data/main/"   # même source que l'atelier
DEBUT_ETAT = "2026-12-27"   # premier soir du firmware 0.12.1 « l'État » : aucun brut plus ancien n'a de portefeuilles
PF_BITS = (1, 2, 4)         # PF_BYTES, PF_BRIDGES, PF_LUCK (mcl_protocol.h), dans l'ordre de portfolio() (mcl_writer.h)


def brut_du_soir(source, ere, jour):
    chemin = f"donnees/ere-{ere:03d}/quotidien/{jour}.json"
    if source.startswith("http"):
        req = urllib.request.Request(source + chemin + "?t=" + str(int(time.time())), headers={"User-Agent": "microcontroland-musee"})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read())
    return json.loads((Path(source) / chemin).read_text(encoding="utf-8"))


def soirs_portefeuilles(ancien, eds, ere, source):
    """Un relevé par soir publié depuis DEBUT_ETAT : délégation ouverte ou non, événements « D », masques à l'édition.
    Les soirs déjà lus (bloc « portefeuilles » de l'ancien musee.json) ne sont jamais relus ; un soir illisible
    (réseau, brut pas encore poussé) est simplement retenté le lendemain."""
    garde = {s["date"]: s for s in ((ancien.get("portefeuilles") or {}).get("soirs") or []) if s.get("ere") == ere}
    for d in eds:
        j = d.get("date")
        if not j or j < DEBUT_ETAT or j in garde:
            continue
        try:
            b = brut_du_soir(source, ere, j)
        except Exception as err:   # réseau, fichier absent : jamais de plantage du musée
            print(f"Portefeuilles : brut du {j} illisible ({err})", file=sys.stderr)
            continue
        if b.get("date") != j or b.get("ere") != ere:
            continue
        pf = (b.get("etat") or {}).get("portefeuilles")
        s = {"ere": ere, "date": j, "ouvert": pf is not None}
        if pf is not None:
            s["evts"] = [[x["tick"], x["heure"], x.get("sous", 0), x["a"], x["b"]] for x in b.get("evenements") or [] if x.get("type") == "D"]
            s["fin"] = {str(m["ministre"]): m["pf"] for m in pf}
        garde[j] = s
    return [garde[k] for k in sorted(garde)]


def portefeuilles(soirs, gouv, mandats):
    """Pour chaque ministre de chaque mandat, ses portefeuilles avec dates. Contrôle : chaque soir, les portefeuilles
    reconstitués doivent être ceux du brut (etat.portefeuilles). Renvoie (ouverture, par_mandat, ecarts)."""
    ouverts = [s for s in soirs if s["ouvert"]]
    if not ouverts:
        return None, None, []
    ouverture = ouverts[0]["date"]
    evts = []
    for s in ouverts:
        for t, h, sous, a, b in s["evts"]:
            j = (date.fromisoformat(s["date"]) - timedelta(days=1)).isoformat() if h > 20 else s["date"]   # après 20 h : la veille
            evts.append({"tick": t, "date": j, "heure": h, "sous": sous, "id": a, "p": b})
    evts.sort(key=lambda x: x["tick"])
    par_mandat, ecarts = [], []
    for i, m in enumerate(mandats):
        ministres = gouv[i] if gouv and i < len(gouv) and gouv[i] is not None else []
        fin_m = (m["fin"]["date"], m["fin"]["heure"] or 0) if m.get("fin") else None
        if fin_m and fin_m < (ouverture, 20):   # mandat fini avant l'ouverture : honorifique, inchangé
            par_mandat.append(None)
            continue
        deb_m = (m["debut"]["date"], m["debut"]["heure"] or 0)
        tenus = {r["id"]: [] for r in ministres}   # id -> [{"p", "debut", "fin", "genre"}]
        actif = {}                                  # p -> (id, entrée de tenus)

        def finir(p, quand, genre):
            if p in actif:
                e = actif.pop(p)[1]
                e["fin"], e["genre"] = quand, genre
        for x in evts:
            k = (x["date"], x["heure"])
            if k < deb_m or (fin_m and k >= fin_m) or x["id"] not in tenus:
                continue
            quand = {"date": x["date"], "heure": x["heure"]}
            if x["sous"] == 0 and 0 <= x["p"] < 3:   # un portefeuille inconnu (MAJ future) est ignoré, jamais affiché de travers
                finir(x["p"], quand, "passe")   # un outil n'est jamais tenu par deux personnes : l'ancien titulaire le perd en silence
                e = {"p": x["p"], "debut": quand, "fin": None, "genre": None}
                tenus[x["id"]].append(e)
                actif[x["p"]] = (x["id"], e)
            elif x["sous"] == 1 and x["p"] == 3:
                for p in [p for p, (cid, _) in actif.items() if cid == x["id"]]:
                    finir(p, quand, "scandale")
            elif x["sous"] == 1 and 0 <= x["p"] < 3 and x["p"] in actif and actif[x["p"]][0] == x["id"]:
                finir(x["p"], quand, "repris")
        # un ministre qui quitte le gouvernement (ou tombe avec lui) rend ses portefeuilles au président (mcl_country.cpp)
        for r in ministres:
            if r["fin"]:
                d_r, f_r = (r["debut"]["date"], r["debut"]["heure"]), (r["fin"]["date"], r["fin"]["heure"])
                for e in tenus[r["id"]]:   # un même ministre peut entrer deux fois : seulement les portefeuilles de ce passage
                    if d_r <= (e["debut"]["date"], e["debut"]["heure"]) < f_r and (e["fin"] is None or (e["fin"]["date"], e["fin"]["heure"]) > f_r):
                        e["fin"], e["genre"] = {"date": r["fin"]["date"], "heure": r["fin"]["heure"]}, "depart"
        par_mandat.append({"ouverture": ouverture, "tenus": tenus})
        # contrôle soir par soir, pour le mandat en cours seulement (le brut ne garde que le gouvernement du soir)
        if not m.get("fin"):
            for s in ouverts:
                if (s["date"], 20) < deb_m:
                    continue
                attendu = {}
                for cid, liste in tenus.items():
                    for e in liste:
                        if (e["debut"]["date"], e["debut"]["heure"]) <= (s["date"], 20) and (e["fin"] is None or (e["fin"]["date"], e["fin"]["heure"]) > (s["date"], 20)):
                            attendu[str(cid)] = attendu.get(str(cid), 0) | PF_BITS[e["p"]]
                publie = {k: v & 7 for k, v in s["fin"].items() if v & 7}   # seuls les trois portefeuilles de la 0.12.1
                if attendu != publie:
                    ecarts.append({"date": s["date"], "attendu": attendu, "publie": publie})
    return ouverture, par_mandat, ecarts


PF_TXT = {
    "fr": {"noms": ["ministre des Octets publics (impôts)", "ministre des Ponts (embargo)", "ministre de la Chance (loterie)"],
           "etat": " · ministre d'État (les trois portefeuilles)",
           "depuis": "{f} depuis le {d1}",
           "du_au": "{f} du {d1} au {d2}{fin}",
           "fins": {"repris": ", repris par le président", "scandale": ", perdu après le scandale", "passe": ", confié à un autre", "depart": ""},
           "sans": "  ↳ sans portefeuille",
           "sous": "Fonctions : portefeuilles confiés par le président depuis le {d}",
           "humour": ["Le président délègue : les ministres décident, et portent le chapeau, ce qui était le but.",
                      "Ministre des Octets publics : le seul ministère où l'on compte vraiment.",
                      "Ministre des Ponts : chargé de les ouvrir, et surtout de les fermer.",
                      "Ministre de la Chance : nommé au mérite, selon le palais.",
                      "Sans portefeuille : les mains libres, et les poches aussi."],
           "vrai": "Depuis le {d} (firmware 0.12.1), chaque jour à midi, un président qui veut des ministres confie chacun des trois portefeuilles "
                   "au ministre le plus loyal : Octets publics (taux de l'impôt, subventions), Ponts (embargo, blocus), Chance (loterie). "
                   "Ce ministre en décide avec son propre cerveau de président, sans rien apprendre. Le président garde la censure, la répression, "
                   "l'équité, le revenu minimum, la banque centrale, les nominations et les limogeages ; l'agence pour l'emploi marche seule : "
                   "il n'y a pas de ministre du Travail. Portefeuilles, dates et heures : fichier brut quotidien du dépôt de données, contrôlé chaque soir."},
    "en": {"noms": ["Minister of Public Bytes (taxes)", "Minister of Bridges (embargo)", "Minister of Luck (lottery)"],
           "etat": " · Minister of State (all three portfolios)",
           "depuis": "{f} since {d1}",
           "du_au": "{f} from {d1} to {d2}{fin}",
           "fins": {"repris": ", taken back by the president", "scandale": ", lost after the scandal", "passe": ", handed to another", "depart": ""},
           "sans": "  ↳ without portfolio",
           "sous": "Offices: portfolios handed out by the president since {d}",
           "humour": ["The president delegates: ministers now decide, and take the blame, which was the point.",
                      "Minister of Public Bytes: the only ministry where anything actually counts.",
                      "Minister of Bridges: in charge of opening them, and mostly of closing them.",
                      "Minister of Luck: appointed on merit, according to the palace.",
                      "Without portfolio: hands free, pockets too."],
           "vrai": "Since {d} (firmware 0.12.1), every day at noon, a president who wants ministers hands each of the three portfolios "
                   "to the most loyal minister: Public Bytes (tax rate, subsidies), Bridges (embargo, blockade), Luck (lottery). "
                   "That minister decides with their own presidential brain, without learning anything. The president keeps censorship, repression, "
                   "fairness, the minimum income, the central bank, appointments and dismissals; the employment agency runs by itself: "
                   "there is no Minister of Labour. Portfolios, dates and times: the daily raw file in the data repository, checked every evening."},
}


GV = {
    "fr": {
        "titre": "Gouvernement de {nom}",
        "sous": "Fonction des ministres : honorifique",
        "du_au": "{nom} ({r}) · du {d1} {h1} au {d2} {h2}{fin}",
        "depuis": "{nom} ({r}) · depuis le {d1} {h1}, en fonction",
        "fins": {"limoge": " (limogeage)", "remanie": " (remaniement)", "mandat_revolte": " (chute du gouvernement)", "mandat_coup": " (chute du gouvernement)"},
        "ancien": " · ancien président", "futur": " · futur président", "deja": " · déjà ministre sous {p}",
        "seul": "Aucun ministre : le président a gouverné seul, honneurs compris.",
        "humour": ["Fonction de chaque ministre : honorifique. Le palais n'a jamais précisé de quoi.",
                   "Fonction : honorifique. Aucun dossier n'a été égaré, faute de dossier.",
                   "Fonction : honorifique. Le titre était fourni ; le bureau, non.",
                   "Fonction : honorifique. Le président décidait ; les ministres approuvaient, à titre honorifique.",
                   "Fonction : honorifique. Les ministres en conviennent : personne ne les a jamais contredits."],
        "vrai": "À ce jour, le firmware ne confie aucune tâche aux ministres : ils entrent au gouvernement, en sortent ou sont limogés ; "
                "leur charisme apaise un peu la colère du pays et ils votent volontiers pour le président sortant. "
                "Noms, dates et heures : rubrique Gouvernement des éditions publiées de La Puce Libre, contrôlée chaque soir contre le relevé du gouvernement.",
        "vrai_passe": "Pendant ce mandat, le firmware ne confiait aucune tâche aux ministres : ils entraient au gouvernement, en sortaient ou étaient limogés ; "
                      "leur charisme apaisait un peu la colère du pays et ils votaient volontiers pour le président sortant. Les portefeuilles sont venus après. "
                      "Noms, dates et heures : rubrique Gouvernement des éditions publiées de La Puce Libre, contrôlée chaque soir contre le relevé du gouvernement.",
        "txt": "Gouvernement",
    },
    "en": {
        "titre": "{nom}'s government",
        "sous": "Ministers' office: honorary",
        "du_au": "{nom} ({r}) · {d1} {h1} to {d2} {h2}{fin}",
        "depuis": "{nom} ({r}) · since {d1} {h1}, in office",
        "fins": {"limoge": ", sacked", "remanie": ", reshuffled out", "mandat_revolte": ", fell with the government", "mandat_coup": ", fell with the government"},
        "ancien": " · former president", "futur": " · future president", "deja": " · previously a minister under {p}",
        "seul": "No ministers: the president governed alone, honours included.",
        "humour": ["Each minister's office: honorary. The palace never specified of what.",
                   "Office: honorary. No file was ever lost, for want of a file.",
                   "Office: honorary. The title came with the job; the desk did not.",
                   "Office: honorary. The president decided; the ministers approved, in an honorary capacity.",
                   "Office: honorary. The ministers agree that nobody has ever contradicted them."],
        "vrai": "To this day, the firmware gives ministers no task at all: they join the government, leave it or get sacked; "
                "their charisma soothes the country's anger a little, and they tend to vote for the sitting president. "
                "Names, dates and times: the Government column of the published editions of La Puce Libre, checked every evening against the government roll.",
        "vrai_passe": "During this term, the firmware gave ministers no task at all: they joined the government, left it or got sacked; "
                      "their charisma soothed the country's anger a little, and they tended to vote for the sitting president. Portfolios came later. "
                      "Names, dates and times: the Government column of the published editions of La Puce Libre, checked every evening against the government roll.",
        "txt": "Government",
    },
}


def plaque_gouvernement(G, m, i, ministres, lg, pf=None, ouverture=None):
    """La plaque posée sous le portrait : une ligne par ministre, puis la fonction (honorifique, ou les portefeuilles
    dès que la délégation est ouverte, 1.4.2), puis ce qui est vrai."""
    X, H, P = GV[lg], G.L[lg]["h"], PF_TXT[lg]
    nom = m["nom"] or (f"No. {m['id']}" if lg == "en" else f"n° {m['id']}")
    lignes = []
    for r in ministres:
        rg = (G.REGION_EN.get(r["region"], r["region"]) if lg == "en" else r["region"]) or "?"
        tag = (X["ancien"] if r["ancien_president"] else "") + (X["futur"] if r["futur_president"] else "")
        if r.get("deja_sous"):
            tag += X["deja"].format(p=", ".join(dict.fromkeys(r["deja_sous"])))
        sous_lignes = []
        if pf:
            d_r = (r["debut"]["date"], r["debut"]["heure"])
            f_r = (r["fin"]["date"], r["fin"]["heure"]) if r["fin"] else None
            siens = [e for e in pf["tenus"].get(r["id"], []) if d_r <= (e["debut"]["date"], e["debut"]["heure"]) and (f_r is None or (e["debut"]["date"], e["debut"]["heure"]) < f_r)]
            if {e["p"] for e in siens if e["fin"] is None or e["genre"] == "depart"} == {0, 1, 2}:   # les trois tenus jusqu'au bout
                tag += P["etat"]
            morceaux = []
            for e in siens:   # une seule sous-ligne par ministre : la plaque 3D ne grandit que d'une ligne
                f, d1 = P["noms"][e["p"]], G.date_courte(e["debut"]["date"], lg)
                if e["fin"]:
                    morceaux.append(P["du_au"].format(f=f, d1=d1, d2=G.date_courte(e["fin"]["date"], lg), fin=P["fins"].get(e["genre"], "")))
                else:
                    morceaux.append(P["depuis"].format(f=f, d1=d1))
            if morceaux:
                sous_lignes.append("  ↳ " + (" ; " if lg == "fr" else "; ").join(morceaux))
            if not siens and (f_r is None or f_r > (pf["ouverture"], 20)):   # en fonction après l'ouverture, sans rien recevoir
                sous_lignes.append(P["sans"])
        d1, h1 = G.date_courte(r["debut"]["date"], lg), H(r["debut"]["heure"])
        if r["fin"]:
            lignes.append(X["du_au"].format(nom=r["nom"], r=rg, d1=d1, h1=h1, d2=G.date_courte(r["fin"]["date"], lg), h2=H(r["fin"]["heure"]),
                                            fin=X["fins"].get(r["fin"]["genre"], "")) + tag)
        else:
            lignes.append(X["depuis"].format(nom=r["nom"], r=rg, d1=d1, h1=h1) + tag)
        lignes += sous_lignes
    if pf:
        d = G.date_courte(pf["ouverture"], lg)
        return {"titre": X["titre"].format(nom=nom), "sous": P["sous"].format(d=d), "lignes": lignes or [X["seul"]],
                "humour": P["humour"][i % len(P["humour"])], "vrai": P["vrai"].format(d=d)}
    return {"titre": X["titre"].format(nom=nom), "sous": X["sous"], "lignes": lignes or [X["seul"]],
            "humour": X["humour"][i % len(X["humour"])], "vrai": X["vrai_passe"] if ouverture else X["vrai"]}


def salles_portraits(entree, ere, ctx):
    G, gal = ctx["galerie_py"], ctx["galerie"]
    if not gal or gal.get("ere") != ere or not gal.get("ouvert") or not gal.get("mandats"):
        return []
    ms = gal["mandats"]
    gv = ctx.get("gouvernements") or [None] * len(ms)
    oeuvres = []
    for i, m in enumerate(ms):
        suivant = ms[i + 1] if i + 1 < len(ms) else None
        p = m.get("portrait")
        oeuvres.append({
            "id": m["id"], "nom": m["nom"], "region": m["region"],
            "svg": G.PEINDRE[gal.get("style") or G.STYLE_PORTRAIT](p["poids"], m["nom"]) if p else None,
            "poids": p["poids"] if p else None, "fichier": p["fichier"] if p else None,
            "cartel": {lg: cartel_portrait(G, m, i, lg, suivant) for lg in ("en", "fr")},
        })
        if i < len(gv) and gv[i] is not None:
            oeuvres[-1]["ministres"] = [{"id": r["id"], "nom": r["nom"], "region": r["region"], "debut": r["debut"], "fin": r["fin"]} for r in gv[i]]
            pm = ctx.get("portefeuilles")
            pf = pm[i] if pm and i < len(pm) else None
            oeuvres[-1]["gouvernement"] = {lg: plaque_gouvernement(G, m, i, gv[i], lg, pf, ctx.get("ouverture_pf")) for lg in ("en", "fr")}
    salle = {"id": entree["id"], "type": "portraits", "titre": entree["titre"], "lien": entree.get("lien"),
             "verifier": entree.get("verifier", []), "oeuvres": oeuvres}
    en_fonction = next((o for o, m in zip(oeuvres, ms) if not m["fin"] and o["poids"]), None)
    if en_fonction:
        salle["statue"] = {"id": en_fonction["id"], "nom": en_fonction["nom"], "poids": en_fonction["poids"], "fichier": en_fonction["fichier"]}
    return [salle]


def region_de(cid, lg, A):
    if not isinstance(cid, int) or not 1 <= cid <= 120:   # pas d'artiste ce soir-là (ou numéro impossible) : jamais de plantage
        return "?"
    r = A.REGIONS[(cid - 1) // 20]
    return A.REGION_EN.get(r, r) if lg == "en" else r


def salles_dessins(entree, ere, ctx):
    # Soir fermé (aucune région n'a envoyé tous ses poids : 120 dessins à null, pas d'artiste, ex. 10/11/2026) :
    # la salle garde le dernier vrai soir, comme le mur des artistes. Rien n'est inventé ni réécrit.
    jours = [j for j in (ctx["atelier"] or {}).get("jours", [])
             if j.get("ere") == ere and j.get("artiste") and any(j.get("dessins") or [])]
    if not jours:
        return []
    j = jours[-1]
    return [{"id": entree["id"], "type": "dessins", "titre": entree["titre"], "lien": entree.get("lien"), "verifier": entree.get("verifier", []),
             "date": j["date"], "edition": j["edition"], "jourEre": j["jourEre"], "regle": j.get("regle"),
             "president": j.get("president"), "artiste": j.get("artiste"), "dessins": j["dessins"],
             "critique": j.get("critique"), "source": j.get("source")}]


def salles_artistes(entree, ere, ctx):
    """Un tableau par soir de l'atelier ; une salle par mois (la salle du mois en cours s'allonge chaque soir)."""
    A = ctx["atelier_py"]
    jours = [j for j in (ctx["atelier"] or {}).get("jours", []) if j.get("ere") == ere and j.get("artiste") and j.get("dessins")]
    mois = {}
    for j in jours:
        mois.setdefault(j["date"][:7], []).append(j)
    salles = []
    for ym, js in mois.items():
        a, m = (int(x) for x in ym.split("-"))
        titre = {lg: f'{entree["titre"][lg]} · {A.MOIS[lg][m - 1]} {a}' for lg in ("en", "fr")}
        oeuvres = [{"date": j["date"], "edition": j["edition"], "jourEre": j["jourEre"], "id": j["artiste"],
                    "region": A.REGIONS[(j["artiste"] - 1) // 20], "dessin": j["dessins"][j["artiste"] - 1],
                    "cases": j.get("cases"), "critique": j.get("critique"), "source": j.get("source")} for j in js]
        salles.append({"id": f'{entree["id"]}-{ym}', "type": "artistes", "titre": titre, "lien": entree.get("lien"),
                       "verifier": entree.get("verifier", []), "oeuvres": oeuvres})
    return salles


def salles_sculptures(entree, ere, ctx):
    """Les 120 sculptures du dernier soir (sculptures-soir.json) et le cartel du soir (sculptures.json)."""
    S = ctx.get("sculptures_soir") or {}
    if S.get("ere") != ere or not S.get("sculpteur") or not any(S.get("sculptures") or []):
        # Soir fermé (sculptures toutes à null, pas de sculpteur, ex. 10/11/2026) : sculptures-soir.json ne garde que ce soir-là,
        # donc la salle reprend telle quelle celle du musée précédent (dernier vrai soir) au lieu de disparaître.
        for a in (ctx.get("ancien") or {}).get("plan", []):
            if a.get("ere") == ere:
                for x in a.get("salles", []):
                    if x.get("type") == "sculptures" and x.get("id") == entree["id"] and x.get("sculpteur"):
                        return [{k: v for k, v in x.items() if k != "reclame"}]
        return []
    j = next((x for x in reversed((ctx.get("sculptures") or {}).get("jours", [])) if x.get("ere") == ere and x.get("date") == S.get("date")), {})
    return [{"id": entree["id"], "type": "sculptures", "titre": entree["titre"], "lien": entree.get("lien"), "verifier": entree.get("verifier", []),
             "date": S["date"], "edition": S["edition"], "jourEre": S["jourEre"], "regle": S.get("regle"),
             "president": S.get("president"), "sculpteur": S.get("sculpteur"), "sculptures": S["sculptures"],
             "critique": j.get("critique"), "source": S.get("source")}]


def salles_sculpteurs(entree, ere, ctx):
    """Une sculpture par soir ; une salle par mois (la salle du mois en cours s'allonge chaque soir)."""
    A = ctx["atelier_py"]
    jours = [j for j in (ctx.get("sculptures") or {}).get("jours", []) if j.get("ere") == ere and j.get("sculpteur") and j.get("sculpture")]
    mois = {}
    for j in jours:
        mois.setdefault(j["date"][:7], []).append(j)
    salles = []
    for ym, js in mois.items():
        a, m = (int(x) for x in ym.split("-"))
        titre = {lg: f'{entree["titre"][lg]} · {A.MOIS[lg][m - 1]} {a}' for lg in ("en", "fr")}
        oeuvres = [{"date": j["date"], "edition": j["edition"], "jourEre": j["jourEre"], "id": j["sculpteur"],
                    "region": A.REGIONS[(j["sculpteur"] - 1) // 20], "sculpture": j["sculpture"],
                    "deplaces": j.get("deplaces"), "critique": j.get("critique"), "source": j.get("source")} for j in js]
        salles.append({"id": f'{entree["id"]}-{ym}', "type": "sculpteurs", "titre": titre, "lien": entree.get("lien"),
                       "verifier": entree.get("verifier", []), "oeuvres": oeuvres})
    return salles


def salles_glyphes(entree, ere, ctx):
    """L'écriture (âge de l'État civil) : abécédaire, frise des soirs, noms en cartouche, histoire.
    Tout est lu dans ecriture.json ; glyphes et cartouches sont calculés par les fonctions de .github/ecriture.py."""
    E = ctx.get("ecriture_py")
    # Un soir sans aucun lexique reçu (tous les mots à null, ex. 10/11/2026) n'est ni compté ni exposé :
    # sinon l'abécédaire tomberait à 0 et l'histoire montrerait une chute qui n'a pas eu lieu.
    jours = [j for j in (ctx.get("ecriture") or {}).get("jours", [])
             if j.get("ere") == ere and any(any(m for m in (l or [])) for l in (j.get("mots") or {}).values())]
    if E is None or not jours:
        return []
    a = jours[-1]
    premier, histoire, frise = {}, [], []
    for j in jours:
        k = 0
        for c, ligne in j["mots"].items():
            if E.commun(ligne):
                k += 1
                premier.setdefault(c, j["date"])
        histoire.append([j["date"], k, len(j["mots"])])
        s = j.get("soir")
        if s and str(s["idee"]) in j.get("sens", {}):
            mots = [m for m in s["mots"] if m]
            if mots:
                gs = [E.glyphe(m[0], m[1]) for m in mots]
                g = max(gs, key=lambda x: (gs.count(x), -gs.index(x)))
                m = mots[gs.index(g)]
                fr_, en_ = j["sens"][str(s["idee"])]
                frise.append({"date": j["date"], "glyphe": g, "ecrit": m[2], "fr": fr_, "en": en_, "regions": gs.count(g)})
    oeuvres = []
    for c, ligne in a["mots"].items():
        g = E.commun(ligne)
        if g:
            m = next(m for m in ligne if m and E.glyphe(m[0], m[1]) == g)
            fr_, en_ = a["sens"][c]
            oeuvres.append({"idee": int(c), "glyphe": g, "ecrit": m[2], "fr": fr_, "en": en_, "depuis": premier.get(c, a["date"])})
    oeuvres.sort(key=lambda o: (o["depuis"], o["idee"]))
    noms = []
    sons = a.get("sons")
    gal = ctx.get("galerie") or {}
    if sons and gal.get("ere") == ere:
        for m in gal.get("mandats") or []:
            syl = E.syllabes_du_nom(m.get("nom", ""), sons["consonnes"], sons["voyelles"], sons["codas"])
            if syl:
                noms.append({"id": m.get("id"), "nom": m["nom"], "region": m.get("region"), "rangs": E.cartouche(syl),
                             "debut": (m.get("debut") or {}).get("date"), "fin": (m.get("fin") or {}).get("date")})
    return [{"id": entree["id"], "type": "glyphes", "titre": entree["titre"], "lien": entree.get("lien"), "verifier": entree.get("verifier", []),
             "date": a["date"], "edition": a.get("edition"), "jourEre": a.get("jourEre"), "ouverture": jours[0]["date"],
             "idees": len(a["mots"]), "oeuvres": oeuvres, "frise": frise, "noms": noms, "histoire": histoire, "source": a.get("source")}]


def salles_chant(entree, ere, ctx):
    """Le chant de la place (musique primitive, règle C1) : une œuvre par soir, lue telle quelle dans chant.json
    (archive jamais réécrite, écrite par .github/chant.py). Rien n'est recalculé ici."""
    jours = [j for j in (ctx.get("chant") or {}).get("jours", []) if j.get("ere") == ere and j.get("partition")]
    if not jours:
        return []
    cles = ("date", "edition", "jourEre", "regle", "heures", "unisson", "muettes", "frappes", "mot", "mesures", "critique", "partition", "source")
    return [{"id": entree["id"], "type": "chant", "titre": entree["titre"], "lien": entree.get("lien"), "verifier": entree.get("verifier", []),
             "regle": (ctx.get("chant") or {}).get("regle"), "oeuvres": [{k: j.get(k) for k in cles} for j in jours]}]


# ---------------------------------------------------------------- la réclame du musée (humour, Bran 2/11/2026)
# Convention de la maison (comme l'Office du tourisme et l'Ambassade) : la blague est toujours suivie de
# « Ce qui est vrai », calculé à partir des mêmes données. Rien n'est prêté aux Waïnas.

def _s(n, lg, mot_fr, mot_en, pl_fr="s", pl_en="s"):
    return f"{n} {mot_fr}{pl_fr if n > 1 else ''}" if lg == "fr" else f"{n} {mot_en}{pl_en if n != 1 else ''}"


def reclame_salle(s, H):
    """Une plaque d'humour par salle ; les chiffres sont ceux de la salle."""
    if s["type"] == "portraits":
        n = len(s["oeuvres"]); p = sum(1 for o in s["oeuvres"] if o["poids"])
        return {
            "fr": {"titre": "Les présidents restent au rez-de-chaussée : ils n'aiment pas les sous-sols.",
                   "lignes": ["Tous les arts sont sous terre. Le pouvoir, lui, garde la lumière du hall."],
                   "vrai": f"Ce qui est vrai : {_s(n, 'fr', 'président', '')}, {_s(p, 'fr', 'portrait', '')} accroché{'s' if p > 1 else ''} dans le hall ; "
                           "le cerveau du président en fonction est exposé au niveau −5, le planétarium."},
            "en": {"titre": "The presidents stay on the ground floor: they do not like basements.",
                   "lignes": ["All the arts are underground. Power keeps the light of the hall."],
                   "vrai": f"What is true: {_s(n, 'en', '', 'president')}, {_s(p, 'en', '', 'portrait')} on the walls of the hall; "
                           "the brain of the president in office is shown on level −5, the planetarium."}}
    if s["type"] == "chant":
        n = len(s["oeuvres"]); d = s["oeuvres"][-1]
        return {
            "fr": {"titre": "Salle insonorisée : 3 étages de béton au-dessus de vous, les voisins ne se plaignent plus.",
                   "lignes": ["Le chef d'orchestre n'a pas été recruté. La place joue très bien sans lui."],
                   "vrai": f"Ce qui est vrai : {_s(n, 'fr', 'chant', '')} dans cette salle, un par soir ; le dernier a {d['unisson']} heure{'s' if (d['unisson'] or 0) > 1 else ''} "
                           f"sur {d['heures']} à l'unisson des six régions. Personne ne dirige : chaque frappe vient d'un mot écrit par une région (règle C1)."},
            "en": {"titre": "Soundproofed room: 3 floors of concrete above you, the neighbours no longer complain.",
                   "lignes": ["No conductor has been hired. The square plays very well without one."],
                   "vrai": f"What is true: {_s(n, 'en', '', 'song')} in this room, one per evening; the last one has {_s(d['unisson'] or 0, 'en', '', 'hour')} out of {d['heures']} "
                           "in unison across the six regions. Nobody conducts: every beat comes from a word written by a region (rule C1)."}}
    if s["type"] == "dessins":
        k = len(s["dessins"])
        return {
            "fr": {"titre": "Valeur de la collection : inestimable. Personne n'a encore réussi à l'estimer.",
                   "lignes": ["Le marché de l'art n'existe pas encore dans le pays ; les œuvres attendent leur premier collectionneur."],
                   "vrai": f"Ce qui est vrai : {k} dessins de 5 × 5 cases ce soir, un par citoyen, calculés à partir des 81 poids de chaque cerveau (règle B3) ; aucun n'a été vendu."},
            "en": {"titre": "Value of the collection: priceless. Nobody has managed to price it yet.",
                   "lignes": ["The country has no art market yet; the works are waiting for their first collector."],
                   "vrai": f"What is true: {k} drawings of 5 × 5 squares tonight, one per citizen, computed from the 81 weights of each brain (rule B3); none has been sold."}}
    if s["type"] == "artistes":
        n = len(s["oeuvres"])
        return {
            "fr": {"titre": "Collection permanente : un chef-d'œuvre de plus chaque soir, que le critique le veuille ou non.",
                   "lignes": ["Le musée s'agrandit tout seul. Les gardiens demandent une augmentation."],
                   "vrai": f"Ce qui est vrai : {_s(n, 'fr', 'tableau', '', 'x')} dans cette salle, un par soir de l'atelier ; il n'y a pas de gardien."},
            "en": {"titre": "Permanent collection: one more masterpiece every evening, whether the critic likes it or not.",
                   "lignes": ["The museum grows on its own. The attendants are asking for a raise."],
                   "vrai": f"What is true: {_s(n, 'en', '', 'picture')} in this room, one per evening of the studio; there are no attendants."}}
    if s["type"] == "sculptures":
        k = sum(1 for x in s["sculptures"] if x)
        return {
            "fr": {"titre": "Défense de toucher : les œuvres sont fragiles, elles n'existent pas.",
                   "lignes": ["Aucun ciseau, aucun marteau, aucun sculpteur n'a été blessé pendant la fabrication de cette salle."],
                   "vrai": f"Ce qui est vrai : {k} sculptures ce soir, une par citoyen, 127 cubes chacune sur une grille de 8 × 8 × 8, calculées à partir des 81 poids de chaque cerveau (règle S1) ; personne ne les a taillées."},
            "en": {"titre": "Do not touch: the works are fragile, they do not exist.",
                   "lignes": ["No chisel, no hammer and no sculptor was harmed in the making of this room."],
                   "vrai": f"What is true: {k} sculptures tonight, one per citizen, 127 cubes each on an 8 × 8 × 8 grid, computed from the 81 weights of each brain (rule S1); nobody carved them."}}
    if s["type"] == "glyphes":
        k, m = len(s["oeuvres"]), s["idees"]
        return {
            "fr": {"titre": "Orthographe officielle : aucune. Le correcteur orthographique n'a pas encore été inventé.",
                   "lignes": ["Chaque région écrit comme elle parle ; l'Académie attend toujours son premier fauteuil."],
                   "vrai": f"Ce qui est vrai : {k} glyphe{'s' if k > 1 else ''} commun{'s' if k > 1 else ''} sur {m} idées écrites ce soir ; chaque région écrit son propre mot avec la même règle (G1, la hampe), et la passerelle ne garde aucune écriture. Il n'y a pas d'Académie."},
            "en": {"titre": "Official spelling: none. The spell checker has not been invented yet.",
                   "lignes": ["Each region writes as it speaks; the Academy is still waiting for its first chair."],
                   "vrai": f"What is true: {_s(k, 'en', '', 'common glyph')} out of {m} ideas written tonight; each region writes its own word with the same rule (G1, the stem), and the gateway keeps no writing. There is no Academy."}}
    if s["type"] == "sculpteurs":
        n = len(s["oeuvres"])
        return {
            "fr": {"titre": "Chaque soir, un nouveau socle. Le marbrier ne suit plus.",
                   "lignes": ["La salle s'allonge d'elle-même ; l'architecte, qui n'existe pas, n'a pas été prévenu."],
                   "vrai": f"Ce qui est vrai : {_s(n, 'fr', 'sculpture', '')} dans cette salle, une par soir ; le sculpteur du soir est le citoyen dont la sculpture a le plus changé depuis la veille. Il n'y a pas de marbrier."},
            "en": {"titre": "A new plinth every evening. The stonemason can no longer keep up.",
                   "lignes": ["The room lengthens by itself; the architect, who does not exist, was not told."],
                   "vrai": f"What is true: {_s(n, 'en', '', 'sculpture')} in this room, one per evening; the sculptor of the evening is the citizen whose sculpture changed most since the day before. There is no stonemason."}}
    return None


def reclame_hall(M):
    a, sa, o = M["ailes"], M["salles"], M["oeuvres"]
    return {
        "fr": {"titre": "Le plus grand musée virtuel du monde*",
               "lignes": ["* Du pays. Le plus petit aussi. Le seul, en fait.",
                          "Entrée : 0 octet. Vestiaire : inutile, vous n'êtes pas vraiment là."],
               "vrai": f"Ce qui est vrai : {_s(a, 'fr', 'aile', '')} ouverte{'s' if a > 1 else ''}, {_s(sa, 'fr', 'salle', '')}, {_s(o, 'fr', 'œuvre', '')}, toutes calculées à partir des données publiées."},
        "en": {"titre": "The largest virtual museum in the world*",
               "lignes": ["* In the country. Also the smallest. The only one, in fact.",
                          "Admission: 0 bytes. Cloakroom: unnecessary, you are not really here."],
               "vrai": f"What is true: {_s(a, 'en', '', 'wing')} open, {_s(sa, 'en', '', 'room')}, {_s(o, 'en', '', 'work')}, all computed from the published data."},
    }


ARCHITECTE = {
    "fr": {"titre": "Architecte : personne.",
           "lignes": ["Le musée se construit tout seul chaque soir, ce qui a beaucoup réduit les honoraires.",
                      "Merci de ne pas toucher les œuvres, sauf pour lire leur cartel."],
           "vrai": "Ce qui est vrai : un script public relit les données publiées et ajoute les salles ; aucune œuvre n'est dessinée à la main."},
    "en": {"titre": "Architect: nobody.",
           "lignes": ["The museum builds itself every evening, which has kept the fees very low.",
                      "Please do not touch the works, except to read their captions."],
           "vrai": "What is true: a public script reads the published data and adds the rooms; no work is drawn by hand."},
}
HAUTEURS = {"portraits": 6.2}


def cartel_fin(nb_cerveaux):
    """Cartel de sortie, philosophique (idée de Bran, 2/11/2026) : tout un pays sort d'une petite boîte.
    Faits d'Elite : Acornsoft, 1984 ; BBC Micro de 32 Ko de mémoire ; 8 galaxies de 256 systèmes (2 048),
    recalculés à partir de quelques nombres de départ au lieu d'être stockés."""
    octets = nb_cerveaux * 81
    o_fr = f"{octets:,}".replace(",", " ")
    o_en = f"{octets:,}"
    return {
        "fr": {"titre": "Tout un pays dans une boîte",
               "lignes": ["En 1984, le jeu Elite faisait tenir 8 galaxies de 256 planètes dans un ordinateur familial de 32 Ko. "
                          "L'univers n'était pas rangé dans la disquette : il était recalculé, à chaque voyage, à partir de quelques nombres.",
                          "Microcontrôland suit la même idée. Une petite boîte de 7 cartes, au fond d'un garage normand, "
                          "et chaque soir il en sort une République entière : ses élections, sa langue, ses présidents, ses dessins, et ce musée.",
                          f"Les cerveaux de ses {nb_cerveaux} citoyens tiennent en {o_fr} octets. Ce qui est grand, ce n'est pas la boîte : "
                          "c'est la distance entre la boîte et tout ce qu'on y lit."],
               "vrai": f"Ce qui est vrai : 7 cartes ESP32-S3 (1 passerelle, 6 régions) ; {nb_cerveaux} cerveaux de 81 poids d'un octet = {o_fr} octets ; "
                       "chaque œuvre de ce musée est calculée à partir des données publiées."},
        "en": {"titre": "A whole country in a box",
               "lignes": ["In 1984 the game Elite fitted 8 galaxies of 256 planets into a 32 KB home computer. "
                          "The universe was not stored on the disk: it was recomputed, on every journey, from a handful of numbers.",
                          "Microcontrôland follows the same idea. A small box of 7 boards at the back of a Normandy garage, "
                          "and every evening a whole Republic comes out of it: its elections, its language, its presidents, its drawings, and this museum.",
                          f"The brains of its {nb_cerveaux} citizens fit in {o_en} bytes. What is large is not the box: "
                          "it is the distance between the box and everything we read in it."],
               "vrai": f"What is true: 7 ESP32-S3 boards (1 gateway, 6 regions); {nb_cerveaux} brains of 81 one-byte weights = {o_en} bytes; "
                       "every work in this museum is computed from the published data."},
    }


def cartel_fenetre(f):
    """Fenêtres sur le garage (idée de Bran, 2/11/2026 ; photos du 5/11/2026, vérifiées et floutées avant usage).
    Ce ne sont pas des œuvres : elles ne comptent pas dans le nombre d'œuvres du musée."""
    d = f["date"]
    a, m, j = (int(x) for x in d.split("-"))
    mois_fr = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"][m - 1]
    mois_en = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"][m - 1]
    return {
        "fr": {"titre": f'{f["titre"]["fr"]} · Vue depuis la boîte',
               "lignes": ["Ce n'est pas une œuvre : c'est une fenêtre. Elle donne sur " + f["vue"]["fr"] + ". Dehors, c'est-à-dire dedans : le garage normand où vit le pays.",
                          "La boîte n'a pas d'yeux ; quelqu'un a donc pris la photo à sa place."],
               "vrai": f"Ce qui est vrai : vraie photo de l'intérieur du garage où se trouve la boîte, prise le {j}{'er' if j == 1 else ''} {mois_fr} {a} ; "
                       "métadonnées et position GPS retirées, détails qui permettraient de situer le lieu floutés. "
                       "C'est la seule image de ce musée qui n'est pas calculée."},
        "en": {"titre": f'{f["titre"]["en"]} · View from the box',
               "lignes": [f'This is not a work of art: it is a window. It looks out on {f["vue"]["en"]}. Outside, which is to say inside: the Normandy garage where the country lives.',
                          "The box has no eyes, so someone took the picture for it."],
               "vrai": f"What is true: a real photo of the inside of the garage where the box stands, taken on {j} {mois_en} {a}; "
                       "metadata and GPS position removed, details that could locate the place blurred. "
                       "It is the only picture in this museum that is not computed."},
    }


SALLE_FENETRES = {"fr": "Vue depuis la boîte", "en": "View from the box"}


def fenetres(catalogue, racine):
    """Une fenêtre n'apparaît que si sa photo est bien sur le site (sinon, mur plein)."""
    out = []
    for f in catalogue.get("fenetres", []):
        if not (racine / f["image"]).is_file():
            continue
        out.append({"id": f["id"], "image": f["image"], "largeur": f["largeur"], "hauteur": f["hauteur"],
                    "titre": f["titre"], "vue": f["vue"], "cartel": cartel_fenetre(f)})
    return out


TYPES = {"portraits": salles_portraits, "dessins": salles_dessins, "artistes": salles_artistes, "chant": salles_chant,
         "sculptures": salles_sculptures, "sculpteurs": salles_sculpteurs, "glyphes": salles_glyphes}


def controle(salle):
    """Refuse une salle dont l'artiste ou le sculpteur du soir n'est pas un citoyen 1-120 avec une œuvre ce soir-là
    (la page planterait plus loin). L'erreur est rattrapée dans aile() : la salle du musée précédent est gardée."""
    for cle, liste in (("artiste", "dessins"), ("sculpteur", "sculptures")):
        if cle in salle:
            n = salle[cle]
            if not isinstance(n, int) or not 1 <= n <= len(salle.get(liste) or []) or not salle[liste][n - 1]:
                raise ValueError(f"{cle} {n!r} sans œuvre ce soir-là")
    for o in salle.get("oeuvres") or []:
        if salle["type"] in ("artistes", "sculpteurs") and not (isinstance(o.get("id"), int) and 1 <= o["id"] <= 120):
            raise ValueError(f"citoyen {o.get('id')!r} impossible")
    return salle


def aile(ere, ouverte, catalogue, ctx):
    a = {"ere": ere, "etat": "ouverte" if ouverte else "fermee", "figee": False, "salles": []}
    if not ouverte:
        return a
    etapes = ctx["etapes"]
    for entree in catalogue.get("salles", []):
        age = entree.get("age", 0)
        if not (len(etapes) > age and etapes[age].get("ouvert")):
            continue                      # audit des déblocages : une salle n'apparaît jamais avant son âge
        f = TYPES.get(entree.get("type"))
        if f is None:
            print(f"Type de salle inconnu ignoré : {entree.get('type')}", file=sys.stderr)
            continue
        try:
            nouvelles = [controle(x) for x in f(entree, ere, ctx)]
            for x in nouvelles:
                if "niveau" in entree:
                    x["niveau"] = entree["niveau"]   # 1.3 : niveau du bunker (0 = hall, 1 = −1, …), lu par musee.js
            a["salles"].extend(nouvelles)
        except Exception as err:
            # Filet de sécurité (11/11/2026) : une donnée imprévue dans une salle ne fait plus tomber tout le musée.
            # La salle reste telle qu'elle était dans le musée précédent ; l'avertissement apparaît dans l'onglet Actions.
            anciennes = [x for al in (ctx.get("ancien") or {}).get("plan", []) if al.get("ere") == ere
                         for x in al.get("salles", []) if x.get("id") == entree["id"] or str(x.get("id", "")).startswith(entree["id"] + "-")]
            print(f"::warning title=Musée::salle « {entree['id']} » non recalculée ({type(err).__name__}: {err}) ; "
                  f"{len(anciennes)} salle(s) reprise(s) du musée précédent")
            a["salles"].extend({k: v for k, v in x.items() if k != "reclame"} for x in anciennes)
    return a


def annexes(catalogue, institutions):
    par_id = {x.get("id"): x for x in (institutions or {}).get("institutions", [])}
    out = []
    for x in catalogue.get("annexes", []):
        inst = par_id.get(x.get("institution"))
        if not inst:
            continue
        out.append({"id": x["id"], "titre": x["titre"], "etat": "ouverte" if inst.get("etat") == "service" else "chantier",
                    "texte": {"fr": inst["fr"][1], "en": inst["en"][1]}, "lien": x.get("lien")})
    return out


def compter(ailes):
    s = sum(len(a["salles"]) for a in ailes)
    o = 0
    for a in ailes:
        for x in a["salles"]:
            o += len(x.get("oeuvres", [])) + len(x.get("dessins", [])) + (1 if x.get("statue") else 0)
            o += sum(1 for y in x.get("sculptures", []) if y)
            o += len(x.get("noms", [])) + len(x.get("frise", []))   # salle de l'écriture : cartouches et frise des soirs
    return {"ailes": sum(1 for a in ailes if a["etat"] != "fermee"), "salles": s, "oeuvres": o}


ARTS = {"dessin": {"fr": "Art primaire", "en": "Primary art"}, "sculpture": {"fr": "Sculpture", "en": "Sculpture"},
        "chant": {"fr": "Musique", "en": "Music"}, "glyphe": {"fr": "Écriture", "en": "Writing"}}


def nouveautes(courante, ctx):
    """1.4 : la galerie des nouveautés DU MOIS (Bran, 1/12/2026). Pour chaque art, les œuvres du mois en cours (un soir = une
    œuvre), copiées des salles déjà construites ; les étages par thème restent tels quels et les gardent toutes. Ordre des arts :
    du plus récemment ouvert au plus ancien (date lue dans les données publiées, jamais écrite à la main)."""
    if courante.get("etat") == "fermee":
        return None
    ere, S = courante["ere"], courante["salles"]
    un = lambda t: next((x for x in S if x["type"] == t), None)
    tous = lambda t: [o for x in S if x["type"] == t for o in x["oeuvres"]]
    premier = lambda jours, cle: next((j["date"] for j in jours if j.get("ere") == ere and j.get(cle)), None)
    arts = []
    o = tous("artistes")
    if o:
        arts.append({"art": "dessin", "depuis": premier((ctx["atelier"] or {}).get("jours", []), "artiste"), "niveau": 1,
                     "oeuvres": [{"date": x["date"], "edition": x["edition"], "id": x["id"], "region": x["region"], "dessin": x["dessin"],
                                  "cases": x.get("cases"), "critique": x.get("critique"), "source": x.get("source")} for x in o]})
    o = tous("sculpteurs")
    if o:
        arts.append({"art": "sculpture", "depuis": premier((ctx.get("sculptures") or {}).get("jours", []), "sculpteur"), "niveau": 2,
                     "oeuvres": [{"date": x["date"], "edition": x["edition"], "id": x["id"], "region": x["region"], "sculpture": x["sculpture"],
                                  "deplaces": x.get("deplaces"), "critique": x.get("critique"), "source": x.get("source")} for x in o]})
    ch = un("chant")
    if ch and ch["oeuvres"]:
        arts.append({"art": "chant", "depuis": ch["oeuvres"][0]["date"], "niveau": 3,
                     "oeuvres": [{"date": x["date"], "edition": x["edition"], "unisson": x.get("unisson"), "heures": x.get("heures"),
                                  "frappes": x.get("frappes"), "mot": x.get("mot"), "critique": x.get("critique"), "source": x.get("source"),
                                  "partition": [[1 if r else 0 for r in h["r"]] for h in x.get("partition", [])]} for x in ch["oeuvres"]]})
    gl = un("glyphes")
    if gl and gl.get("frise"):
        arts.append({"art": "glyphe", "depuis": gl.get("ouverture"), "niveau": 4,
                     "oeuvres": [{"date": f["date"], "glyphe": f["glyphe"], "ecrit": f["ecrit"], "fr": f["fr"], "en": f["en"],
                                  "regions": f.get("regions")} for f in gl["frise"]]})
    arts = [a for a in arts if a["depuis"] and a["oeuvres"]]
    if not arts:
        return None
    der = max(a["oeuvres"][-1]["date"] for a in arts)
    mois = der[:7]
    for a in arts:
        a["titre"] = ARTS[a["art"]]
        a["oeuvres"] = [x for x in a["oeuvres"] if x["date"][:7] == mois]
    arts = [a for a in arts if a["oeuvres"]]
    if not arts:
        return None
    arts.sort(key=lambda a: (a["depuis"], a["niveau"]), reverse=True)
    ed = next((x["edition"] for a in arts for x in a["oeuvres"] if x["date"] == der and x.get("edition")), None)
    return {"mois": mois, "date": der, "edition": ed, "arts": arts}


def construire(racine, source=SOURCE_BRUT):
    latest = lire(racine / "data" / "latest.json", {})
    catalogue = lire(racine / "musee-catalogue.json", {"salles": [], "annexes": []})
    ancien = lire(racine / "musee.json", {}) if (racine / "musee.json").exists() else {}
    ere = int(latest.get("ere") or 1)
    etapes = (latest.get("ages") or {}).get("etapes") or []
    ctx = {"etapes": etapes, "ancien": ancien, "galerie_py": module(racine, "galerie"), "atelier_py": module(racine, "atelier"),
           "galerie": lire(racine / "galerie.json", None), "atelier": lire(racine / "atelier.json", None),
           "sculptures": lire(racine / "sculptures.json", None) if (racine / "sculptures.json").exists() else None,
           "sculptures_soir": lire(racine / "sculptures-soir.json", None) if (racine / "sculptures-soir.json").exists() else None,
           "ecriture": lire(racine / "ecriture.json", None) if (racine / "ecriture.json").exists() else None,
           "ecriture_py": module(racine, "ecriture") if (racine / ".github" / "ecriture.py").exists() else None,
           "chant": lire(racine / "chant.json", None) if (racine / "chant.json").exists() else None}
    gal = ctx["galerie"]
    ctx["gouvernements"] = gouvernements(racine, gal["mandats"]) if gal and gal.get("mandats") and (racine / "data" / "editions").is_dir() else None
    # 1.4.2 : portefeuilles, lus dans le brut quotidien dès DEBUT_ETAT (rien tant que la délégation n'est pas ouverte)
    eds = sorted({d for d in ((lire(f, {}) or {}).get("date") for f in (racine / "data" / "editions").glob("*.json")) if d}) if (racine / "data" / "editions").is_dir() else []
    soirs = soirs_portefeuilles(ancien, [{"date": d} for d in eds], ere, source)
    ouverture, pm, ecarts = portefeuilles(soirs, ctx["gouvernements"], gal["mandats"]) if gal and gal.get("mandats") else (None, None, [])
    ctx["portefeuilles"], ctx["ouverture_pf"] = pm, ouverture
    for x in ecarts:
        print(f"Portefeuilles : écart le {x['date']} (reconstitué {x['attendu']}, brut {x['publie']})", file=sys.stderr)
    ailes = []
    # Ailes des ères passées : recopiées telles quelles de l'ancien musee.json, jamais recalculées (figées).
    for a in ancien.get("plan", []):
        if a.get("ere", 0) < ere:
            a = dict(a)
            a["figee"] = True
            ailes.append(a)
    ouverte = len(etapes) > MEMOIRE and bool(etapes[MEMOIRE].get("ouvert"))
    courante = aile(ere, ouverte, catalogue, ctx)
    for x in courante["salles"]:
        r = reclame_salle(x, HAUTEURS)
        if r:
            x["reclame"] = r
    ailes.append(courante)
    ailes.sort(key=lambda a: a["ere"])
    M = {
        "format": 1, "version": VERSION, "ere": ere, "jourEre": latest.get("jourEre"),
        "edition": latest.get("day"), "date": latest.get("date"),
        "note": "Construit chaque soir par .github/musee.py à partir des seuls fichiers publiés ; aucune œuvre dessinée à la main. "
                "Poids : entier x 5 / 127, ordre w1[6][10] (biais en dernier) puis w2[3][7]. Dessins : 25 cases, ligne par ligne, 1 = plein. "
                "Sculptures : 512 chiffres, case i*64 + j*8 + k pour X = i, Y = j, Z = k (Z = hauteur), 0 = vide, 1 à 9 = taille du cube.",
        **compter(ailes),   # « ailes », « salles », « oeuvres » : nombres lus aussi par l'Office du tourisme (tourisme.py)
        "annexes": annexes(catalogue, lire(racine / "institutions.json", {})),
        "plan": ailes,
        "suivante": {"ere": ere + 1},
    }
    N = nouveautes(courante, ctx)
    if N:
        M["nouveautes"] = N
    M["reclame"] = reclame_hall(M)
    M["architecte"] = ARCHITECTE
    if soirs:
        M["portefeuilles"] = {"source": "donnees/ere-NNN/quotidien/AAAA-MM-JJ.json (evenements D, etat.portefeuilles)", "ouverture": ouverture,
                              "ecarts": ecarts, "soirs": soirs}
    dessins = next((x["dessins"] for x in courante["salles"] if x["type"] == "dessins"), None)
    M["fin"] = cartel_fin(len(dessins) if dessins else 120)
    F = fenetres(catalogue, racine)
    if F:
        M["fenetres"] = {"salle": SALLE_FENETRES, "liste": F}
    return M


# ---------------------------------------------------------------- la page (visite en texte + bouton 3D)

STYLE = """<style>
.m-entrer{display:flex;flex-wrap:wrap;gap:10px 16px;align-items:center;margin:14px 0 6px}
.m-entrer button{font:600 15px var(--f-data, system-ui);padding:10px 16px;border-radius:8px;border:1px solid var(--ink);background:var(--ink);color:var(--sheet);cursor:pointer}
.m-entrer small{color:var(--muted)}
.m-aile{border-top:2px solid var(--ink);margin-top:26px;padding-top:6px}
.m-salle{border-top:1px solid var(--rule);margin-top:16px;padding-top:6px}
.m-oeuvres{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,190px),1fr));gap:16px;margin:10px 0}
.m-oeuvres figure{margin:0;display:grid;grid-template-columns:minmax(0,1fr);gap:6px;min-width:0}
.m-oeuvres svg{width:100%;height:auto;display:block;background:#fff;border:1px solid var(--rule)}
.m-oeuvres figcaption{font:12.5px/1.5 var(--f-data, system-ui);color:var(--muted);overflow-wrap:anywhere}
.m-oeuvres figcaption b{color:var(--ink);font-size:1.15em}
.m-vide{box-sizing:border-box;width:100%;min-width:0;overflow-wrap:anywhere;aspect-ratio:3/4;display:grid;place-content:center;text-align:center;padding:12px;border:1px dashed var(--rule);color:var(--muted)}
.m-dessin{max-width:96px}
.m-glyphes{grid-template-columns:repeat(auto-fill,minmax(min(100%,120px),1fr))}.m-glyphes svg{max-width:60px}
.m-frise{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0 12px}.m-frise svg{width:40px;height:40px;border:1px solid var(--rule)}
.m-cartouche{max-width:220px;width:100%;height:auto}
.m-sculpture{width:100%;max-width:420px;height:auto;display:block;background:transparent}
.m-oeuvres-l{grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr))}
.m-reclame{margin:10px 0;padding:8px 14px;border-left:3px solid var(--ink)}
.m-reclame p{margin:.3em 0}
.compte{font:13px var(--f-data);color:var(--muted)}
#musee3d{position:fixed;inset:0;z-index:50;background:#121619}
#musee3d[hidden]{display:none}
</style>"""


def svg_dessin(bits, titre):
    n = int(round(len(bits) ** 0.5))
    c = 10
    r = "".join(f'<rect x="{(k % n) * c}" y="{(k // n) * c}" width="{c}" height="{c}" fill="#1d2326"/>' for k, b in enumerate(bits) if b == "1")
    return f'<svg class="m-dessin" viewBox="0 0 {n * c} {n * c}" role="img" aria-label="{e(titre)}"><rect width="{n * c}" height="{n * c}" fill="#fff"/>{r}</svg>'


def svg_sculpture(s, titre):
    """Image fixe pour la visite en texte : les 8 couches (Z = 0 en bas, à gauche), plus foncé = plus grand cube."""
    c, g = 6, 8
    out = []
    for k in range(8):
        ox = k * (g * c + 6)
        out.append(f'<rect x="{ox}" y="0" width="{g * c}" height="{g * c}" fill="#fff" stroke="#c9ccc8" stroke-width="1"/>')
        for i in range(8):
            for j in range(8):
                v = int(s[i * 64 + j * 8 + k])
                if v:
                    out.append(f'<rect x="{ox + i * c}" y="{(7 - j) * c}" width="{c}" height="{c}" fill="#1d2326" fill-opacity="{0.25 + 0.75 * v / 9:.2f}"/>')
    w = 8 * (g * c + 6) - 6
    return f'<svg class="m-sculpture" viewBox="0 0 {w} {g * c}" role="img" aria-label="{e(titre)}">{"".join(out)}</svg>'


def svg_grille(rangs, titre, cls="m-dessin"):
    """Glyphe (chaîne de 25) ou cartouche (liste de rangées) : cases pleines sur fond blanc."""
    if isinstance(rangs, str):
        n = int(round(len(rangs) ** 0.5)); rangs = [rangs[i * n:(i + 1) * n] for i in range(n)]
    h, w, c = len(rangs), len(rangs[0]), 10
    r = "".join(f'<rect x="{x * c}" y="{y * c}" width="{c}" height="{c}" fill="#1d2326"/>' for y, l in enumerate(rangs) for x, b in enumerate(l) if b == "1")
    return f'<svg class="{cls}" viewBox="0 0 {w * c} {h * c}" role="img" aria-label="{e(titre)}"><rect width="{w * c}" height="{h * c}" fill="#fff"/>{r}</svg>'


def plaque_txt(r):
    return (f'<blockquote class="m-reclame"><p><b>{e(r["titre"])}</b></p>' + "".join(f"<p>{e(t)}</p>" for t in r["lignes"])
            + f'<p><small>{e(r["vrai"])}</small></p></blockquote>')


def lignes_dessin(bits):
    n = int(round(len(bits) ** 0.5))
    return " / ".join(bits[i * n:(i + 1) * n].replace("1", "■").replace("0", "□") for i in range(n))


def page(M, latest, lg, G, A):
    L, X = G.L[lg], T[lg]
    pre = "../" if lg == "en" else ""
    autre_lg, autre_nom, autre_rss, autre_titre = L["autre"]
    fr_url, en_url = BASE + "musee.html", BASE + "en/musee.html"
    liens = ["./", "archives.html", "histoire.html", "langue.html", "citoyen.html", "ambassade.html", "tourisme.html", "temple.html", "recherche.html", "projet.html", pre + L["rss"]]
    nav = "\n".join(f'    <a href="{h}">{e(t)}</a>' for h, t in zip(liens, L["menu"]))
    dl = G.date_longue(str(latest.get("date", "")), lg)
    c = M
    corps = []
    ouvert = any(a["etat"] != "fermee" for a in M["plan"])
    if not ouvert:
        corps.append(f'<p>{e(X["ferme"])}</p>')
    else:
        corps.append(f'<div class="m-entrer" id="m-entrer" hidden><button type="button" id="m-bouton">{e(X["entrer"])}</button>'
                     f'<small>{e(X["entrer_note"])}</small></div>')
        corps.append(f'<noscript><p><small>{e(X["pas_js"])}</small></p></noscript>')
        corps.append(f'<h2>{e(X["texte"])}</h2><p>{e(X["texte_intro"])}</p><p>{e(X["bunker"])}</p>')
        corps.append(f'<section class="m-salle"><h3>{e(X["hall"])}</h3><p>{e(X["hall_txt"])}</p>{plaque_txt(M["reclame"][lg])}{plaque_txt(M["architecte"][lg])}<p><i>{e(X["seul"])}</i></p>'
                     f'<p><b>{e(X["hinton"])}.</b> {e(X["hinton_txt"])}</p>'
                     f'<p class="compte">{e(X["compte"].format(a=c["ailes"], s=c["salles"], o=c["oeuvres"], n=M["edition"], d=dl))}</p>')
        for x in M["annexes"]:
            etat = X["annexe_ouverte"] if x["etat"] == "ouverte" else X["annexe_chantier"]
            lien = f' <a href="{e(x["lien"])}">{e(x["lien"])}</a>' if x.get("lien") else ""
            corps.append(f'<p><b>{e(x["titre"][lg])}</b> · {e(etat)} {e(x["texte"][lg])}{lien}</p>')
        corps.append('</section>')
        N = M.get("nouveautes")
        if N:
            corps.append(f'<section class="m-salle" id="nouveautes"><h3>{e(X["niveau"]["0"])} · {e(X["nouv"])}</h3>'
                         f'<p>{e(X["nouv_txt"].format(m=G.date_longue(N["mois"] + "-01", lg).split(" ", 1)[1], d=G.date_longue(N["date"], lg)))}</p>')
            sens = lg == "en"
            for a in N["arts"]:
                corps.append(f'<h4>{e(X["nouv_art"].format(a=a["titre"][lg], d=G.date_longue(a["depuis"], lg), v=a["niveau"], k=len(a["oeuvres"])))}</h4><div class="m-oeuvres">')
                for o in a["oeuvres"]:
                    crit = "".join(f"<br>{e(t)}" for t in ((o.get("critique") or {}).get(lg) or []))
                    if a["art"] == "dessin":
                        fig, leg = svg_grille(o["dessin"], str(o["id"])), X["nouv_dessin"].format(id=o["id"], r=o["region"])
                    elif a["art"] == "glyphe":
                        fig, leg = svg_grille(o["glyphe"], o["ecrit"]), X["nouv_glyphe"].format(m=o["ecrit"], s=o["en"] if sens else o["fr"])
                    elif a["art"] == "sculpture":
                        fig, leg = "", X["nouv_sculpture"].format(id=o["id"], r=o["region"])
                    else:
                        fig, leg = "", X["nouv_chant"].format(u=_s(o["unisson"] or 0, lg, "heure", "hour"), h=o["heures"], f=o["frappes"])
                    corps.append(f'<figure>{fig}<figcaption>{e(G.date_longue(o["date"], lg))}<br><b>{e(leg)}</b>{crit}</figcaption></figure>')
                corps.append('</div>')
            corps.append('</section>')
        for a in M["plan"]:
            corps.append(f'<section class="m-aile"><h2>{e(X["aile"].format(ere=a["ere"]))}</h2>')
            if a["etat"] == "fermee":
                corps.append(f'<p>{e(X["aile_fermee"].format(ere=a["ere"]))}</p></section>')
                continue
            if a.get("figee"):
                corps.append(f'<p><i>{e(X["aile_figee"].format(ere=a["ere"]))}</i></p>')
            for s in a["salles"]:
                niv = X["niveau"].get(str(s.get("niveau")), "") if not a.get("figee") else ""
                corps.append(f'<section class="m-salle"><h3>{e(niv + " · " if niv else "")}{e(s["titre"][lg])}</h3>' + (plaque_txt(s["reclame"][lg]) if s.get("reclame") else ""))
                if s["type"] == "portraits":
                    if s.get("statue"):
                        st = s["statue"]
                        corps.append(f'<p><b>{e(X["statue"].format(nom=st["nom"]))}.</b> {e(X["statue_txt"])}</p>')
                    figs = []
                    for o in s["oeuvres"]:
                        k = o["cartel"][lg]
                        art = o["svg"] if o["svg"] else f'<div class="m-vide"><b>{e(k["vide"][0])}</b><span>{e(k["vide"][1])}</span></div>'
                        txt = "<br>".join(e(t) for t in [k["info"]] + k["lignes"] + k["bas"])
                        gv = (o.get("gouvernement") or {}).get(lg)
                        if gv:
                            txt += (f'<br><br><b>{e(gv["titre"])}</b> · <i>{e(gv["sous"])}</i><br>' + "<br>".join(e(t) for t in gv["lignes"])
                                    + f'<br><i>{e(gv["humour"])}</i>')
                        figs.append(f'<figure>{art}<figcaption><b>{e(k["nom"])}</b><br>{txt}</figcaption></figure>')
                    corps.append(f'<div class="m-oeuvres">{"".join(figs)}</div>')
                elif s["type"] == "dessins":
                    a_id = s["artiste"]
                    corps.append(f'<p><b>{e(X["dessins_titre"].format(d=G.date_longue(s["date"], lg), n=s["edition"]))}.</b> '
                                 f'{e(X["dessins_txt"].format(k=len(s["dessins"]), a=a_id, r=region_de(a_id, lg, A)))}</p>')
                    cr = (s.get("critique") or {}).get(lg) or []
                    corps.append("".join(f"<p><i>{e(t)}</i></p>" for t in cr))
                elif s["type"] == "sculptures":
                    a_id = s["sculpteur"]
                    corps.append(f'<p><b>{e(X["sculptures_titre"].format(d=G.date_longue(s["date"], lg), n=s["edition"]))}.</b> '
                                 f'{e(X["sculptures_txt"].format(k=sum(1 for x in s["sculptures"] if x), a=a_id, r=region_de(a_id, lg, A)))}</p>')
                    cr = (s.get("critique") or {}).get(lg) or []
                    corps.append("".join(f"<p><i>{e(t)}</i></p>" for t in cr))
                    if a_id and s["sculptures"][a_id - 1]:
                        corps.append(f'<figure>{svg_sculpture(s["sculptures"][a_id - 1], X["sculptures_txt"].format(k=1, a=a_id, r=region_de(a_id, lg, A)))}'
                                     f'<figcaption><small>{e(X["couches"])}</small></figcaption></figure>')
                elif s["type"] == "sculpteurs":
                    figs = []
                    for o in s["oeuvres"]:
                        rg = A.REGION_EN.get(o["region"], o["region"]) if lg == "en" else o["region"]
                        cap = X["sculpteur"].format(d=G.date_longue(o["date"], lg), id=o["id"], r=rg, c=o["deplaces"] if o["deplaces"] is not None else "?")
                        cr = (o.get("critique") or {}).get(lg) or []
                        figs.append(f'<figure>{svg_sculpture(o["sculpture"], cap)}<figcaption><b>{e(cap)}</b><br>{"<br>".join(e(t) for t in cr)}</figcaption></figure>')
                    corps.append(f'<div class="m-oeuvres m-oeuvres-l">{"".join(figs)}</div><p><small>{e(X["couches"])}</small></p>')
                elif s["type"] == "glyphes":
                    corps.append(f'<p><b>{e(X["glyphes_titre"].format(d=G.date_longue(s["date"], lg), n=s["edition"]))}.</b> '
                                 f'{e(X["glyphes_txt"].format(k=len(s["oeuvres"]), m=s["idees"], o=G.date_longue(s["ouverture"], lg)))}</p>')
                    sens = 1 if lg == "en" else 0
                    figs = "".join(f'<figure>{svg_grille(o["glyphe"], o["ecrit"])}<figcaption><b>{e(o["ecrit"])}</b><br>{e(o["en"] if sens else o["fr"])}'
                                   f'{"" if o["depuis"] == s["ouverture"] else " · " + e(G.date_longue(o["depuis"], lg))}<br>{e(lignes_dessin(o["glyphe"]))}</figcaption></figure>'
                                   for o in s["oeuvres"])
                    corps.append(f'<h4>{e(X["abc"])}</h4><div class="m-oeuvres m-glyphes">{figs}</div>')
                    if s["frise"]:
                        corps.append(f'<h4>{e(X["frise"])}</h4><p>{e(X["frise_txt"])} '
                                     + " · ".join(f'{e(f["ecrit"])} ({e(f["en"] if sens else f["fr"])}, {e(f["date"][8:].lstrip("0"))}/{e(f["date"][5:7].lstrip("0"))})' for f in s["frise"]) + "</p>"
                                     + '<div class="m-frise">' + "".join(svg_grille(f["glyphe"], f["ecrit"]) for f in s["frise"]) + "</div>")
                    if s["noms"]:
                        figs = []
                        for o in s["noms"]:
                            a_, b_ = G.date_longue(o["debut"], lg), G.date_longue(o["fin"], lg) if o["fin"] else None
                            cap = X["pres_de"].format(a=a_, b=b_) if b_ else X["pres_dep"].format(a=a_)
                            rg = A.REGION_EN.get(o["region"], o["region"]) if lg == "en" else o["region"]
                            figs.append(f'<figure>{svg_grille(o["rangs"], o["nom"], "m-cartouche")}<figcaption><b>{e(o["nom"])}</b><br>{e(rg)} · {e(cap)}</figcaption></figure>')
                        corps.append(f'<h4>{e(X["noms"])}</h4><p>{e(X["noms_txt"])}</p><div class="m-oeuvres">{"".join(figs)}</div>')
                    corps.append(f'<h4>{e(X["histoire"])}</h4><p>' + " · ".join(e(X["hist"].format(d=G.date_longue(d_, lg), k=k_)) for d_, k_, _ in s["histoire"]) + "</p>")
                elif s["type"] == "chant":
                    corps.append(f'<p><b>{e(X["chant_titre"].format(k=len(s["oeuvres"])))}.</b> {e(X["chant_txt"])}</p><ul>')
                    for o in reversed(s["oeuvres"]):
                        cr = (o.get("critique") or {}).get(lg) or []
                        corps.append(f'<li>{e(X["chant_soir"].format(d=G.date_longue(o["date"], lg), n=o["edition"], u=_s(o["unisson"] or 0, lg, "heure", "hour"), h=o["heures"], f=o["frappes"], m=o["mot"]))}'
                                     + (f'<br><i>{e(cr[0])}</i>' if cr else "") + '</li>')
                    corps.append('</ul>')
                elif s["type"] == "artistes":
                    figs = []
                    for o in s["oeuvres"]:
                        rg = A.REGION_EN.get(o["region"], o["region"]) if lg == "en" else o["region"]
                        cap = X["artiste"].format(d=G.date_longue(o["date"], lg), id=o["id"], r=rg, c=o["cases"])
                        if o["cases"] is None:   # 1.3 : premier soir (rien à comparer) ou soir sans dessin la veille
                            cap = cap.rsplit(" · ", 1)[0]
                        cr = (o.get("critique") or {}).get(lg) or []
                        figs.append(f'<figure>{svg_dessin(o["dessin"], cap)}<figcaption><b>{e(cap)}</b><br>'
                                    f'{e(lignes_dessin(o["dessin"]))}<br>{"<br>".join(e(t) for t in cr)}</figcaption></figure>')
                    corps.append(f'<div class="m-oeuvres">{"".join(figs)}</div>')
                bouts = []
                if s.get("lien"):
                    a_lien = '<a href="' + e(s["lien"]) + '">' + e(s["lien"]) + '</a>'
                    bouts.append(f'<p>{X["voir"].format(lien=a_lien)}</p>')
                if s.get("verifier"):
                    ls = ", ".join(f'<a href="{e(v)}">{e(v)}</a>' for v in s["verifier"])
                    bouts.append(f'<p><small>{X["verifier"].format(liens=ls)}</small></p>')
                corps.append("".join(bouts) + "</section>")
            corps.append('</section>')
        st = next((x["statue"] for a in M["plan"] if a["etat"] != "fermee" and not a.get("figee") for x in a["salles"] if x.get("statue")), None)
        if st:
            corps.append(f'<section class="m-aile"><h2>{e(X["cerveau"])}</h2><p>{e(X["cerveau_txt"].format(nom=st["nom"]))}</p></section>')
        if M.get("fin"):
            corps.append(f'<section class="m-aile"><h2>{e(M["fin"][lg]["titre"])}</h2>' + "".join(f"<p>{e(t)}</p>" for t in M["fin"][lg]["lignes"])
                         + f'<p><small>{e(M["fin"][lg]["vrai"])}</small></p></section>')
        if M.get("fenetres"):
            F = M["fenetres"]
            figs = "".join(f'<figure><img src="{pre}{e(f["image"])}" width="{f["largeur"]}" height="{f["hauteur"]}" loading="lazy" '
                           f'style="width:100%;height:auto" alt="{e(f["cartel"][lg]["lignes"][0])}">'
                           f'<figcaption><b>{e(f["titre"][lg])}</b><br>{e(f["vue"][lg])}</figcaption></figure>' for f in F["liste"])
            corps.append(f'<section class="m-aile"><h2>{e(F["salle"][lg])}</h2><p>{e(F["liste"][0]["cartel"][lg]["lignes"][0].split(". ")[0])}.</p>'
                         f'<div class="m-oeuvres">{figs}</div><p><small>{e(F["liste"][0]["cartel"][lg]["vrai"])}</small></p></section>')
        corps.append(f'<section class="m-aile"><h2>{e(X["suivante"].format(ere=M["suivante"]["ere"]))}</h2><p>{e(X["suivante_txt"])}</p></section>')
        ls = ", ".join('<a href="' + pre + f + '">' + f + '</a>' for f in ("musee.json", "musee-catalogue.json"))
        corps.append(f'<p><small>{X["verifier"].format(liens=ls)}</small></p>')
    maj = X["maj_le"].format(n=latest.get("day", "?"), d=dl)
    haut = X["haut"].format(ere=M["ere"], jour=M.get("jourEre") or "?")
    return f"""<!doctype html>
<html lang="{lg}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="icon" href="{pre}favicon.ico" sizes="32x32">
<link rel="icon" href="{pre}favicon.svg" type="image/svg+xml">
<title>{e(X["titre"])} — Microcontrôland</title>
<meta name="description" content="{e(X["desc"])}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="La Puce Libre — Microcontrôland">
<meta property="og:title" content="{e(X["titre"])} — Microcontrôland">
<meta property="og:description" content="{e(X["desc"])}">
<link rel="alternate" hreflang="fr" href="{fr_url}">
<link rel="alternate" hreflang="en" href="{en_url}">
<link rel="alternate" hreflang="x-default" href="{fr_url}">
<link rel="alternate" type="application/rss+xml" title="La Puce Libre" href="{pre}{L["rss"]}">
<link rel="alternate" type="application/rss+xml" title="{e(autre_titre)}" hreflang="{autre_lg}" href="{pre}{autre_rss}">
<link rel="alternate" type="application/json" href="{pre}musee.json">
<link rel="stylesheet" href="{pre}style.css">
<script src="{pre}mesure.js" defer></script>
{STYLE}
</head>
<body>
<div class="wrap">
  <header class="mast">
    <div class="top"><span>{e(L["mast"][0])}</span><span>{e(X["titre"])}</span></div>
    <div class="title"><a href="./">La Puce <span>Libre</span></a></div>
    <p class="tag">{e(L["tag"])}</p>
  </header>
  <nav class="main" aria-label="Navigation">
{nav}
  </nav>

  <div class="prose">
    <p class="compte">{e(haut)}</p>
    <h1>{e(X["titre"])}</h1>
    <p class="chapo">{e(X["chapo"])}</p>
    {"".join(corps)}
    <p><small>{e(X["pied"])}</small></p>
    <p><small>{e(maj)}</small></p>
  </div>

  <footer class="site">
    <span><a href="./">{e(L["retour"])}</a></span>
    <span><a href="{'en/' if lg == 'fr' else '../'}musee.html">{e(autre_nom)}</a></span>
    <span><a href="mentions.html">{e(L["mentions"])}</a></span>
  </footer>
</div>
<div id="musee3d" hidden></div>
{'<script>window.MCL_BASE = "../";</script>' if lg == "en" else ""}
<script src="{pre}reglages.js"></script>
<script src="{pre}commun.js"></script>
<script src="{pre}lang.js"></script>
<script src="{pre}musee.js?v={VERSION}" defer></script>
</body>
</html>
"""


def mettre_a_jour(racine, source=SOURCE_BRUT):
    latest = lire(racine / "data" / "latest.json", {})
    M = construire(racine, source)
    G, A = module(racine, "galerie"), module(racine, "atelier")
    (racine / "musee.json").write_text(json.dumps(M, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    (racine / "musee.html").write_text(page(M, latest, "fr", G, A), encoding="utf-8")
    (racine / "en").mkdir(exist_ok=True)
    (racine / "en" / "musee.html").write_text(page(M, latest, "en", G, A), encoding="utf-8")
    c = M
    print(f"musée : {c['ailes']} aile(s) ouverte(s), {c['salles']} salle(s), {c['oeuvres']} œuvre(s)")
    return M


def main():
    args = sys.argv[1:]
    source = args.pop(args.index("--source") + 1) if "--source" in args else SOURCE_BRUT   # essais : un dossier local
    args = [a for a in args if a != "--source"]
    mettre_a_jour(Path(args[0] if args else "."), source)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
# Microcontrôland : alerte automatique (31/12/2026).
#
# Contrôle de SANTÉ TECHNIQUE du pays, fait depuis GitHub et non depuis la passerelle
# (une carte éteinte ne peut pas prévenir qu'elle est éteinte). Silence quand tout va bien :
# le script finit en succès ; s'il trouve un souci, il finit en échec, et GitHub envoie
# alors son courriel habituel « Run failed » à Bran. Rien d'autre n'est envoyé nulle part.
#
# Ce que le script lit, et RIEN d'autre :
#   - data/latest.json du site : date, numéro, bloc « systeme » (régions présentes à 20 h) ;
#   - le relevé brut du jour (dépôt microcontroland-data) : firmware, heuresManquantes,
#     heures[].utc, présence de chaque région chaque heure, memoireLibre (passerelle et
#     régions), notes systeme (démarrages, publication).
#   Jamais les citoyens, la politique, la langue, l'économie ni aucune grandeur de l'étude 02 :
#   le fichier est lu, mais seuls ces champs techniques sont consultés et affichés.
# Le script n'écrit rien dans aucun dépôt (permission « contents: read »), ne crée aucune issue
# (les issues du dépôt sont lues par le pays comme des contacts) et n'affiche rien de privé.
#
# Usage : python3 .github/alerte.py [--mode soir|matin] [--quand "AAAA-MM-JJ HH:MM"] [--creneau "40 19 * * *"]
#   --quand : rejoue le contrôle comme s'il avait tourné à cette heure de Paris (essais sur le passé).

import argparse, json, os, sys, time, urllib.request, urllib.error, urllib.parse
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
SITE = "branbriere/microcontroland"
DATA = "branbriere/microcontroland-data"
BRUT = "donnees/ere-001/quotidien/{d}.json"

# Seuils (choisis le 31/12/2026 sur les relevés du 25/11 au 30/12) :
HEURE_LIMITE = (20, 30)          # l'édition de 20 h doit être en ligne à 20 h 30
MEMOIRE_PASSERELLE_MIN = 75_000  # normal 0.12.2 : ~104 000 ; 27/12 (publication en échec) : 67 228
MEMOIRE_REGION_MIN = 100_000     # normal 0.12.x : ~148 000 à 187 000
HEURES_MUETTES_SUITE = 3         # une même région muette 3 heures de suite
CAUSES_GRAVES = ("plantage", "chien de garde", "baisse de tension")

# Créneaux du workflow : chacun ne vaut qu'en heure d'hiver OU en heure d'été (l'autre s'arrête en silence).
CRENEAUX = {"40 19 * * *": ("soir", 1), "40 18 * * *": ("soir", 2),
            "10 7 * * *": ("matin", 1), "10 6 * * *": ("matin", 2)}


def lire(url, brut=False):
    entetes = {"User-Agent": "microcontroland-alerte", "Accept": "application/vnd.github+json"}
    jeton = os.environ.get("GITHUB_TOKEN")
    if jeton and "api.github.com" in url:
        entetes["Authorization"] = "Bearer " + jeton
    derniere = None
    for essai in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=entetes), timeout=60) as r:
                corps = r.read()
                return corps if brut else json.loads(corps)
        except urllib.error.HTTPError as e:
            derniere = e
            if e.code in (401, 403, 404):
                break
            time.sleep(10 * (essai + 1))
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            derniere = e
            time.sleep(10 * (essai + 1))
    raise RuntimeError(f"GitHub illisible ({url.split('?')[0]}) : {derniere}")


LOCAL = {}   # essais hors ligne : --local DOSSIER_SITE DOSSIER_DONNEES (clones git), sans aucun appel réseau


def dernier_commit(depot, chemin, avant_utc):
    if depot in LOCAL:
        import subprocess
        out = subprocess.run(["git", "-C", LOCAL[depot], "log", "-1", "--format=%H %cI",
                              "--until=" + avant_utc.isoformat(), "--", chemin],
                             capture_output=True, text=True, check=True).stdout.split()
        return {"sha": out[0], "commit": {"committer": {"date": out[1]}}} if out else None
    q = urllib.parse.urlencode({"path": chemin, "until": avant_utc.strftime("%Y-%m-%dT%H:%M:%SZ"), "per_page": 1})
    l = lire(f"https://api.github.com/repos/{depot}/commits?{q}")
    return l[0] if l else None


def fichier(depot, sha, chemin):
    if depot in LOCAL:
        import subprocess
        return json.loads(subprocess.run(["git", "-C", LOCAL[depot], "show", f"{sha}:{chemin}"],
                                         capture_output=True, check=True).stdout)
    return json.loads(lire(f"https://raw.githubusercontent.com/{depot}/{sha}/{chemin}", brut=True))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--mode", choices=["soir", "matin"], default=None)
    p.add_argument("--quand", default="")
    p.add_argument("--creneau", default="")
    p.add_argument("--local", nargs=2, metavar=("SITE", "DONNEES"))
    a = p.parse_args()
    if a.local:
        LOCAL[SITE], LOCAL[DATA] = a.local

    if a.quand.strip():
        maintenant = datetime.strptime(a.quand.strip(), "%Y-%m-%d %H:%M").replace(tzinfo=PARIS)
    else:
        maintenant = datetime.now(timezone.utc).astimezone(PARIS)
    mode = a.mode
    if a.creneau.strip() in CRENEAUX:
        mode, decalage = CRENEAUX[a.creneau.strip()]
        if maintenant.utcoffset() != timedelta(hours=decalage):
            print("Créneau de l'autre saison (heure d'été / d'hiver) : rien à faire.")
            return 0
    mode = mode or ("soir" if maintenant.hour >= 12 else "matin")

    limite = maintenant.replace(hour=HEURE_LIMITE[0], minute=HEURE_LIMITE[1], second=0, microsecond=0)
    jour = maintenant.date() if maintenant >= limite else maintenant.date() - timedelta(days=1)
    d = jour.isoformat()
    t_utc = maintenant.astimezone(timezone.utc)

    alertes, infos = [], []

    # 1. L'édition du soir est-elle en ligne ?
    c = dernier_commit(SITE, "data/latest.json", t_utc)
    if not c:
        alertes.append("Impossible de trouver data/latest.json sur le site.")
    else:
        ed = fichier(SITE, c["sha"], "data/latest.json")
        heure = datetime.fromisoformat(c["commit"]["committer"]["date"].replace("Z", "+00:00")).astimezone(PARIS)
        if ed.get("date") != d:
            alertes.append(f"L'édition du {d} n'est pas en ligne. Dernière édition parue : n° {ed.get('day')} "
                           f"du {ed.get('date')} (déposée le {heure:%d/%m à %H h %M}).")
        else:
            infos.append(f"Édition n° {ed.get('day')} du {d} en ligne ({heure:%d/%m à %H h %M}).")
            if heure > limite.replace(year=jour.year, month=jour.month, day=jour.day):
                infos.append("Elle est parue après 20 h 30 (en retard, mais elle est là).")
            s = ed.get("systeme") or {}
            if s.get("regions") is not None and s.get("regionsTotal") and s["regions"] < s["regionsTotal"]:
                alertes.append(f"À l'heure de l'édition, seules {s['regions']} régions sur {s['regionsTotal']} ont répondu.")
            for k in ("internet", "journal"):
                if s.get(k) not in (None, "ok"):
                    alertes.append(f"L'édition signale « {k} : {s.get(k)} ».")

    # 2. Le relevé brut du jour est-il publié ?
    chemin = BRUT.format(d=d)
    c = dernier_commit(DATA, chemin, t_utc)
    if not c:
        alertes.append(f"Le relevé brut du {d} n'est pas publié (microcontroland-data).")
    elif mode == "matin":
        infos.append(f"Relevé brut du {d} publié.")
    else:
        # 3. Santé technique du jour (seulement le soir ; le matin ne fait que le rappel de parution).
        b = fichier(DATA, c["sha"], chemin)
        infos.append(f"Relevé brut du {d} publié, firmware {b.get('firmware')}.")
        manq = b.get("heuresManquantes") or []
        if manq:
            alertes.append(f"{len(manq)} heure(s) du pays manquante(s) dans le relevé du {d}.")
        heures = b.get("heures") or []
        if len(heures) < 24:
            alertes.append(f"Le relevé du {d} ne compte que {len(heures)} heures sur 24.")
        noms = ["Mines", "Champs", "Raffineries", "Barrage", "Port", "Ville"]
        suite, pire, muettes = [0] * 6, [(0, "")] * 6, 0
        mem_gw, mem_rg = [], []
        for h in heures:
            hp = datetime.fromisoformat(str(h.get("utc", "")).replace("Z", "+00:00")).astimezone(PARIS) if h.get("utc") else None
            sy = h.get("systeme") or {}
            if sy.get("memoireLibre") is not None:
                mem_gw.append((sy["memoireLibre"], hp))
            for i, r in enumerate((h.get("regions") or [None] * 6)[:6]):
                if not r:
                    muettes += 1
                    suite[i] += 1
                    if suite[i] > pire[i][0]:
                        pire[i] = (suite[i], f"{hp:%d/%m %H h}" if hp else "?")
                else:
                    suite[i] = 0
                    m = (r.get("systeme") or {}).get("memoireLibre")
                    if m is not None:
                        mem_rg.append((m, noms[i]))
        for i, (n, fin) in enumerate(pire):
            if n >= HEURES_MUETTES_SUITE:
                alertes.append(f"Région {noms[i]} muette {n} heures de suite (jusqu'à {fin}).")
        if muettes:
            infos.append(f"{muettes} région(s)-heure(s) muette(s) dans la journée (seuil d'alerte : une région "
                         f"{HEURES_MUETTES_SUITE} h de suite).")
        if mem_gw:
            m, hp = min(mem_gw, key=lambda x: x[0])
            ligne = f"mémoire libre de la passerelle au plus bas : {m:,} octets".replace(",", " ") + (f" ({hp:%d/%m à %H h})" if hp else "")
            if m < MEMOIRE_PASSERELLE_MIN:
                alertes.append(ligne.capitalize() + f" (seuil {MEMOIRE_PASSERELLE_MIN:,}).".replace(",", " "))
            else:
                infos.append(ligne.capitalize() + ".")
        if mem_rg:
            m, nom = min(mem_rg, key=lambda x: x[0])
            if m < MEMOIRE_REGION_MIN:
                alertes.append(f"Mémoire libre de la région {nom} au plus bas : {m:,} octets (seuil {MEMOIRE_REGION_MIN:,}).".replace(",", " "))
        notes = (b.get("systeme") or {}).get("notes") or []
        dem = [n for n in notes if n.get("type") == "demarrage"]
        graves = [n for n in dem if any(g in str(n.get("detail", "")) for g in CAUSES_GRAVES)]
        if graves:
            alertes.append(f"{len(graves)} redémarrage(s) anormal(aux) de la passerelle : "
                           + "; ".join(sorted({str(n.get('detail')) for n in graves})) + ".")
        if dem and not graves:
            infos.append(f"{len(dem)} démarrage(s) de la passerelle (causes : "
                         + ", ".join(sorted({str(n.get('detail', '')).split('cause : ')[-1] for n in dem})) + ").")
        pub = [n for n in notes if n.get("type") == "publication"]
        if pub:
            infos.append(f"{len(pub)} essai(s) de publication en échec dans la journée (la passerelle réessaie seule).")

    titre = f"Contrôle du {mode} ({maintenant:%d/%m/%Y %H h %M}, Paris) pour la journée du {d}"
    texte = [f"## {titre}", ""]
    if alertes:
        texte += ["**À regarder :**", ""] + [f"- {x}" for x in alertes] + [""]
    else:
        texte += ["Tout va bien.", ""]
    texte += ["Pour information :", ""] + [f"- {x}" for x in infos]
    print("\n".join(texte))
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write("\n".join(texte) + "\n")
    for x in alertes:
        print(f"::error title=Microcontrôland::{x}")
    return 1 if alertes else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except RuntimeError as e:
        print(f"::error title=Contrôle impossible::{e} (ce n'est peut-être pas le pays : GitHub peut être en panne).")
        sys.exit(2)

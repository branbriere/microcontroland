# Œil à détection quantique — niveau 1 (16-29 novembre 2026)

*Version de référence : [README.en.md](README.en.md) (anglais). Section à part du site des données, sans lien avec les données du pays.*

Prototype d'un générateur de hasard physique : une caméra (Seeed XIAO ESP32-S3 Sense, capteur OV3660, image en niveaux de gris 160 × 120) éclairée par une LED à travers des diffuseurs, dans une boîte noire. Le nombre de photons reçus par chaque pixel fluctue : c'est le **bruit de grenaille**, dont la variance croît comme la moyenne. Le montage **mesure** ce bruit et en tire des bits ; il ne calcule rien de façon quantique. Carte autonome, reliée par USB à un PC, hors de la boîte des sept cartes du pays.

## Résultat (premier contrôle, pas une certification)

| Question | Critère fixé d'avance | Résultat | Relevé |
|---|---|---|---|
| Le bruit est-il dominé par les photons ? | droite variance–moyenne, R² ≥ 0,95 et pente > 0, sur ≥ 5 poses à pixels utiles (écart n° 1) | **Atteint** : R² 0,994 (11 poses, 27/11, gain 20) et **R² 0,986** (9 poses, 29/11, montage retenu, gain 20). Non atteint au gain 8 (R² 0,946 et 0,944). | `releve-2026-11-27-0912`, `releve-2026-11-29-1444`, `-0913`, `-1446` |
| Bits bruts du bit faible (`b`) | proportion, séries et corrélation « OK » | **Échec** sur tous les relevés (séries z de −9 à −35) | tous |
| Bits par comparaison d'images (`d`, V0 à V3) | idem | **Échec** (écarts n° 2 et 3) | `-1506`, `-1515` |
| Von Neumann dans chaque paire d'images (V4, V5, V6) | idem ; la variante OK la plus rapide est retenue | Exploration : seule **V5** OK (pixel 1 sur 8, ligne 1 sur 2) | `-1520` |
| Confirmation de V5 sur données neuves | 64 blocs, bits bruts OK | **OK** : 32 768 bits, 50,40 % de 1 (z +1,46), séries z +1,17, corrélation −0,006, χ² des octets 255 (≈ 255 attendu) ; ~460 bits bruts/s, ~14 bits blanchis/s (corrigé le 6/12/2026, voir COR-001) | `releve-2026-11-29-1534` |
| Bits blanchis (SHA-256) et témoin `esp_random` | OK | OK partout | tous |

Tests : `code/analyse/releve-v0.4.py analyse <relevé>` (proportion de 1, test des séries, corrélation d'un bit au suivant, χ² des octets).

## À déclarer

- **Sept variantes** de tirage ont été essayées le 29/11 (V0 à V6) : seule la confirmation sur données neuves fait foi. Les 64 blocs de confirmation ont été tirés en deux séries de 32 qui se suivent (une série est coupée à 10 minutes par la carte), réglages identiques.
- Les critères ont changé quatre fois ; chaque écart au protocole a été rédigé **avant** la mesure suivante (`protocole/`). La pente positive de l'écart n° 1 a été ajoutée après avoir vu des données exploratoires.
- Premier contrôle seulement : pas encore de batterie NIST SP 800-22 ni dieharder (il faut plusieurs Mo, donc plusieurs heures de tirage).
- Le capteur passe par un traitement d'image (ISP) qu'on ne coupe pas entièrement ; le bit faible contient aussi du bruit thermique et de lecture. On ne prétend pas à un hasard « quantique pur » : la courbe dit seulement que le bruit de grenaille domine dans la plage mesurée.
- Le champ `led` de la commande `i` est un texte fixe du programme (« 10 kOhm ») : la résistance réellement montée est indiquée dans les écarts (470 Ω depuis le 27/11).
- Les relevés du 21/11 ont été écrits avec un accent mal encodé dans l'en-tête (« Ã© ») : laissés tels quels.
- `releve-v0.4.py` affiche `chi² octets nan` pour les blocs blanchis de 32 blocs : défaut d'affichage connu, non corrigé dans le code publié.
- Le croquis v0.1.6 n'a pas été gardé à part : ses variantes V0-V3 sont reprises à l'identique dans la v0.1.7.
- Le protocole du 16/11 est publié avec une demi-phrase retirée (renvoi à un projet non public), signalée dans le texte.

## Contenu

| Dossier | Contenu |
|---|---|
| `releves/` | 22 relevés bruts `.jsonl` du 21 au 29/11/2026, **échecs compris**, jamais retouchés : une ligne JSON par message de la carte + une ligne d'en-tête (date, commandes). Le premier essai date du 21/11 (aucun relevé du 16 au 20/11). |
| `protocole/` | protocole du 16/11 et écarts n° 1 à 4 (v0.1.3, v0.1.5, v0.1.6, v0.1.7). |
| `code/oeil_solo/` | croquis Arduino v0.1 à v0.1.7 (sauf v0.1.6, voir plus haut). |
| `code/analyse/` | `releve.py` v0.1 à v0.4 (enregistrement et tests) ; `enregistre.ps1`, enregistreur Windows de même format. |
| `boitier/` | boîtier imprimable : macros FreeCAD v0.1 à v0.3, OpenSCAD v0.1, fichiers STL. Le montage retenu le 29/11 utilise le boîtier v0.3 (3 diffuseurs). |
| `SHA256SUMS` | empreintes de tous les fichiers du dossier. |

Correspondance relevé → croquis : 21/11 et 22/11 21 h 49 → v0.1.1 ; 22/11 22 h 01 à 27/11 9 h 03 → v0.1.2 ; 27/11 9 h 12 à 29/11 14 h 46 → v0.1.3 ; 29/11 14 h 53 et 14 h 57 → v0.1.4 ; 15 h 06 → v0.1.5 ; 15 h 15 → v0.1.6 ; 15 h 20 et 15 h 34 → v0.1.7 (heure française ; le numéro est aussi dans chaque relevé, champ `oeil`).

## Qui a fait quoi

| Rôle | Qui |
|---|---|
| Idée de l'Œil, matériel, montage, impression du boîtier, idée du boîtier v0.3, décisions à chaque écart | Bran Brière (ORCID 0009-0003-0439-8028) |
| Protocole, écarts, croquis, scripts d'analyse, plans du boîtier, lancement des mesures sur le PC de Bran, analyse et rédaction | Claude (IA, Anthropic), simple crédit |

## Licence

Données et textes : CC BY 4.0. Code (croquis, scripts, macros) : MIT.

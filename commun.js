// Outils communs à toutes les pages : langue, lecture des données, âges de la civilisation.
// Une rubrique dont l'âge n'est pas encore atteint affiche « en attente d'évolution de la civilisation ».
(function () {
  const LANG = document.documentElement.lang === 'en' ? 'en' : 'fr';
  const BASE = window.MCL_BASE || '';
  const q = location.search;
  const MODE = /[?&]demo\b/.test(q) ? 'demo' : '';   // ?essai n'existe plus sur le site public (11 octobre 2026)   // ?essai : répétition générale · ?demo : pays d'exemple déjà évolué
  const DATA = BASE + (MODE === 'essai' ? 'repetition/' : MODE === 'demo' ? 'demo/' : '');
  const T = (v) => (v && typeof v === 'object' && !Array.isArray(v)) ? (v[LANG] ?? v.fr ?? '') : (v ?? '');
  const esc = (s) => String(T(s)).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  const get = (u) => fetch(DATA + u, { cache: 'no-store' }).then((r) => { if (!r.ok) throw new Error(u + ' ' + r.status); return r.json(); });
  // Avant la première édition, le fichier n'existe pas : le pays est alors à l'âge de la Fondation, jour 0.
  const DAY0 = {"jour": 0, "ages": {"age": 0, "etapes": [{"nom": {"fr": "la Fondation", "en": "the Founding"}, "ouvre": {"fr": "La gazette paraît chaque soir.", "en": "The paper comes out every evening."}, "ouvert": true, "progres": {"fr": "", "en": ""}}, {"nom": {"fr": "la Parole", "en": "Speech"}, "ouvre": {"fr": "Les régions partagent leurs premiers mots : la page « La langue » s'ouvre.", "en": "The regions share their first words: the “Language” page opens."}, "ouvert": false, "progres": {"fr": "0/10 mots communs", "en": "0/10 shared words"}}, {"nom": {"fr": "la Mémoire", "en": "Memory"}, "ouvre": {"fr": "Le pays tient ses annales : records et passé des personnages, page « Histoire ».", "en": "The country keeps its annals: records and the characters' pasts, on the “History” page."}, "ouvert": false, "progres": {"fr": "jour 0/14, 0/3 règnes ou 0/6 élections", "en": "day 0/14, 0/3 reigns or 0/6 elections"}}, {"nom": {"fr": "l'État civil", "en": "the Civil Registry"}, "ouvre": {"fr": "Chaque citoyen est inscrit au registre : on peut en adopter un et le suivre.", "en": "Every citizen is entered in the registry: you can adopt one and follow them."}, "ouvert": false, "progres": {"fr": "jour 0/21, 0/20 mots communs", "en": "day 0/21, 0/20 shared words"}}, {"nom": {"fr": "la Diplomatie", "en": "Diplomacy"}, "ouvre": {"fr": "L'ambassade ouvre : questions du mois et lettre de l'ambassadeur.", "en": "The embassy opens: questions of the month and the ambassador's letter."}, "ouvert": false, "progres": {"fr": "jour 0/30, 0/28 mots communs", "en": "day 0/30, 0/28 shared words"}}, {"nom": {"fr": "la Curiosité", "en": "Curiosity"}, "ouvre": {"fr": "Le Centre de recherche émet un message vers l'extérieur et écoute.", "en": "The Research Centre sends a message to the outside and listens."}, "ouvert": false, "progres": {"fr": "jour 0/60, 0/34 mots communs, 0/5 jours de paix", "en": "day 0/60, 0/34 shared words, 0/5 peaceful days"}}]}};
  let latestP = null;
  const latest = () => latestP || (latestP = fetch(DATA + 'data/latest.json', { cache: 'no-store' }).then((r) => { if (r.status === 404) return DAY0; if (!r.ok) throw new Error('latest ' + r.status); return r.json(); }));
  const REGION = ['Mines', 'Champs', 'Raffineries', 'Barrage', 'Port', 'Ville'];
  const REGION_EN = { Mines: 'Mines', Champs: 'Fields', Raffineries: 'Refineries', Barrage: 'Dam', Port: 'Harbour', Ville: 'City' };
  const rn = (r) => { const name = typeof r === 'number' ? REGION[r] : r; return LANG === 'en' ? (REGION_EN[name] || name) : name; };
  const fmtDate = (iso, opts) => new Date(iso + 'T12:00:00').toLocaleDateString(LANG === 'en' ? 'en-GB' : 'fr-FR', opts || { day: 'numeric', month: 'long', year: 'numeric' });
  const L = LANG === 'en'
    ? { ages: 'The ages of the civilisation', open: 'reached', waitK: 'Waiting for the civilisation to evolve', waitT: (n) => `This section opens in the age of ${n}`,
        where: 'Where the country stands', locked: 'Not open yet: the civilisation has not reached this age', age: 'Age', noData: 'The country has not published anything yet.',
        temple: 'The Temple has not been consecrated yet', demo: 'Demo: a sample country that has already lived 100 days. Nothing here comes from the real box.', essai: 'Dress rehearsal: these pages show gateway tests.' }
    : { ages: 'Les âges de la civilisation', open: 'atteint', waitK: 'En attente d\'évolution de la civilisation', waitT: (n) => `Cette rubrique s'ouvrira à l'âge de ${n}`,
        where: 'Où en est le pays', locked: 'Pas encore ouvert : la civilisation n\'a pas atteint cet âge', age: 'Âge', noData: 'Le pays n\'a encore rien publié.',
        temple: 'Le Temple n\'est pas encore consacré', demo: 'Démonstration : un pays d\'exemple qui a déjà vécu 100 jours. Rien ici ne vient de la vraie boîte.', essai: 'Répétition générale : ces pages montrent des essais de la passerelle.' };
  const ageOf = (e) => (e && e.ages ? e.ages.age : 0);

  // La frise des âges : étapes atteintes, et ce qui manque pour la suivante.
  function frise(e) {
    if (!e || !e.ages) return '';
    return `<ol class="frise">${e.ages.etapes.map((s, i) => `<li class="${s.ouvert ? 'ok' : i === e.ages.age + 1 ? 'soon' : 'later'}"><b>${esc(s.nom).replace(/^(la |l'|the )/i, (m) => m.charAt(0).toUpperCase() + m.slice(1))}</b>` +
      `<span>${s.ouvert ? L.open : esc(s.progres)}</span></li>`).join('')}</ol>`;
  }

  // Panneau d'attente d'une rubrique fermée.
  function wait(el, need, e) {
    const s = e && e.ages ? e.ages.etapes[need] : null;
    el.innerHTML = `<div class="wait"><div class="k2">${L.waitK}</div><h2>${s ? L.waitT(esc(s.nom)) : L.noData}</h2>` +
      (s ? `<p>${esc(s.ouvre)}</p><p class="prog"><b>${L.where}${LANG === 'en' ? ': ' : ' : '}</b>${esc(s.progres) || '—'}</p>` : '') + frise(e) + '</div>';
  }

  // ——— Menu du site (1.0, 30/11/2026) : un seul plan pour toutes les pages, construit ici.
  // Sans JavaScript, chaque page garde son ancien menu écrit en dur (repli).
  // Ordinateur : 8 entrées dont « Le pays » et « Institutions » qui s'ouvrent ; téléphone : « Le journal » + « ☰ Menu ».
  const EN = LANG === 'en';
  const DATA_SITE = 'https://branbriere.github.io/microcontroland-data/';
  const RSS = EN ? '../feed-en.xml' : 'feed.xml';
  const X_URL = 'https://x.com/MCLEmbassy';   // compte X de l'Ambassade : évolutions du pays et humour (confirmé par Bran le 1/12/2026)
  const PAGE = (location.pathname.split('/').pop() || 'index.html');
  const M = EN ? {
    journal: 'The paper', pays: 'The country', inst: 'Institutions', musee: 'The Museum', amb: 'The Embassy', tour: 'Tourism', proj: 'The project', data: 'The data', menu: 'Menu', close: 'Close',
    paysL: [['archives.html', 'Archive'], ['histoire.html', 'History'], ['langue.html', 'The language'], ['citoyen.html', 'My citizen'], ['contre-enquete.html', 'Counter-investigations'], ['organigramme.html', 'Who does what']],
    instG: [
      ['Diplomacy', [['ambassade.html', 'The Embassy', 'Denials, letters, visa'], ['guichet.html', 'The Ambassador\'s counter', 'Put your question'], ['douane.html', 'Digital customs', 'Today\'s visa refusals']], 0],
      ['Economy', [['tresor.html', 'Public Treasury', 'Taxes, coffers, subsidies', 'tresor'], ['banque.html', 'Central Bank', 'The byte, printed or refused', 'banque'], ['agence.html', 'Job Agency', 'Workers crossing the bridges', 'agence']], 0],
      ['Knowledge and culture', [['tourisme.html', 'Tourist Office', 'Sights, words, leaflet'], ['vu-d-ailleurs.html', 'Seen from abroad', 'What the world says about us'], ['bibliotheque.html', 'National Library', 'The country\'s books'], ['institut.html', 'Polling Institute', 'The country in charts'], ['temple.html', 'The Temple', 'Opens with religion'], ['recherche.html', 'Research Centre', 'Extraterritorial, for researchers']], 1],
      ['National treasures', [['relique.html', 'Hall of the Relic', 'The national game'], ['oeil.html', 'The quantum generator', 'The Eye, a national treasure'], ['hyperintelligence.html', 'Kouha-Waïna', 'The Hyperintelligence, a gift from the Creator'], [null, 'The Creator\'s Book', 'Soon at the museum, level −6']], 2],
    ],
    all: 'All institutions', allS: 'the Republic Under Construction', cta: 'Ask the Ambassador a question', ctaS: 'Answers in diplomatic cant, based on tonight\'s paper', also: 'Also', rss: 'RSS feed', soon: 'coming',
    plan: 'Site map', versions: 'The version log', mentions: 'Legal notice', regles: 'The rules of the world', x: 'The Embassy on X', decouvrir: 'The country in 5 minutes',
  } : {
    journal: 'Le journal', pays: 'Le pays', inst: 'Institutions', musee: 'Le Musée', amb: 'L\'Ambassade', tour: 'Le tourisme', proj: 'Le projet', data: 'Les données', menu: 'Menu', close: 'Fermer',
    paysL: [['archives.html', 'Archives'], ['histoire.html', 'Histoire'], ['langue.html', 'La langue'], ['citoyen.html', 'Mon citoyen'], ['contre-enquete.html', 'Contre-enquêtes'], ['organigramme.html', 'Qui fait quoi']],
    instG: [
      ['Diplomatie', [['ambassade.html', 'L\'Ambassade', 'Démentis, courrier, visa'], ['guichet.html', 'Le guichet de l\'Ambassadeur', 'Posez votre question'], ['douane.html', 'La douane numérique', 'Les refus de visa du jour']], 0],
      ['Économie', [['tresor.html', 'Trésor public', 'Impôts, caisses, subventions', 'tresor'], ['banque.html', 'Banque centrale', 'L\'octet, imprimé ou refusé', 'banque'], ['agence.html', 'Agence pour l\'emploi', 'Les travailleurs qui passent les ponts', 'agence']], 0],
      ['Savoir et culture', [['tourisme.html', 'Office du tourisme', 'Sites, mots utiles, dépliant'], ['vu-d-ailleurs.html', 'Vu d\'ailleurs', 'Ce que le monde dit de nous'], ['bibliotheque.html', 'Bibliothèque nationale', 'Les livres du pays'], ['institut.html', 'Institut de sondage', 'Le pays en graphiques'], ['temple.html', 'Le Temple', 'Ouvre avec la religion'], ['recherche.html', 'Centre de recherche', 'Extraterritorial, pour les chercheurs']], 1],
      ['Trésors nationaux', [['relique.html', 'La Salle de la Relique', 'Le jeu national'], ['oeil.html', 'Le générateur quantique', 'L\'Œil, trésor national'], ['hyperintelligence.html', 'Kouha-Waïna', 'L\'Hyperintelligence, cadeau du Créateur'], [null, 'Le Livre du Créateur', 'Bientôt au musée, niveau −6']], 2],
    ],
    all: 'Toutes les institutions', allS: 'la République en chantier', cta: 'Poser une question à l\'Ambassadeur', ctaS: 'Réponse en langue de bois, d\'après le journal du soir', also: 'Et aussi', rss: 'Flux RSS', soon: 'à venir',
    plan: 'Plan du site', versions: 'Le carnet des versions', mentions: 'Mentions légales', regles: 'Les règles du monde', x: 'L\'Ambassade sur X', decouvrir: 'Le pays en 5 minutes',
  };
  const cur = (h) => (h === PAGE || (h === './' && PAGE === 'index.html')) ? ' aria-current="page"' : '';
  const lien = ([h, t, s]) => h
    ? `<a href="${h}"${cur(h)}>${esc(t)}${s ? `<small>${esc(s)}</small>` : ''}</a>`
    : `<span class="soon">${esc(t)} <em>${esc(M.soon)}</em>${s ? `<small>${esc(s)}</small>` : ''}</span>`;
  // Ordinateur : trois colonnes ; la 3e case d'un groupe dit sa colonne (Diplomatie et Économie l'une sous l'autre, 31/12/2026).
  const colonnes = () => [0, 1, 2].map((c) => `<div class="mcol" style="display:flex;flex-direction:column;gap:14px;min-width:0">${M.instG.filter((x) => (x[2] ?? 0) === c).map(([g, it]) => groupe(g, it)).join('')}</div>`).join('');
  const groupe = (titre, items) => `<div class="mgrp"><h3>${esc(titre)}</h3>${items.map(lien).join('')}</div>`;
  const ext = (h, t) => `<a href="${h}" class="ext" rel="noopener">${esc(t)}<span aria-hidden="true"> ↗</span></a>`;
  const ouvert = (k) => M.instG.some(([, it]) => it.some(([h]) => h === k)) ? 'inst' : M.paysL.some(([h]) => h === k) ? 'pays' : '';
  // Institutions qui naissent dans le pays (0.12 « l'État ») : un lien muni d'une clé (4e case) n'apparaît que si
  // ouvertures.json, écrit chaque soir par .github/economie.py, donne une date d'ouverture pour cette clé (audit des déblocages).
  // Le dernier état connu est gardé dans le navigateur pour éviter un menu qui saute ; le fichier fait foi.
  const OUV_CLE = 'mcl-ouvertures';
  let OUV = {};
  try { OUV = JSON.parse(localStorage.getItem(OUV_CLE) || '{}') || {}; } catch (err) { OUV = {}; }
  const INST_TOUT = M.instG;
  const filtrer = () => { M.instG = INST_TOUT.map(([g, it, c]) => [g, it.filter((x) => !x[3] || OUV[x[3]]), c]).filter(([, it]) => it.length); };
  const nav = document.querySelector('nav.main');
  function construireMenu() {
  if (nav) {
    const ici = ouvert(PAGE);
    nav.classList.add('m2');
    nav.innerHTML =
      `<a href="./"${cur('./')} class="m-journal">${esc(M.journal)}</a>` +
      `<span class="mdd m-big"><button type="button" aria-expanded="false" aria-controls="mp-pays"${ici === 'pays' ? ' class="here"' : ''}>${esc(M.pays)}</button>` +
        `<div class="mpanel mpanel-pays" id="mp-pays" hidden>${groupe(M.pays, M.paysL)}</div></span>` +
      `<span class="mdd m-big"><button type="button" aria-expanded="false" aria-controls="mp-inst"${ici === 'inst' ? ' class="here"' : ''}>${esc(M.inst)}</button>` +
        `<div class="mpanel" id="mp-inst" hidden><div class="mcols">${colonnes()}</div>` +
        `<p class="mall"><a href="chantiers.html">${esc(M.all)}${EN ? ": " : " : "}${esc(M.allS)} →</a></p></div></span>` +
      `<a href="musee.html"${cur('musee.html')} class="m-big">${esc(M.musee)}</a>` +
      `<a href="ambassade.html"${cur('ambassade.html')} class="m-big">${esc(M.amb)}</a>` +
      `<a href="tourisme.html"${cur('tourisme.html')} class="m-big">${esc(M.tour)}</a>` +
      `<a href="projet.html"${cur('projet.html')} class="m-big">${esc(M.proj)}</a>` +
      `<span class="m-big">${ext(DATA_SITE, M.data)}</span>` +
      `<button type="button" class="m-burger" aria-expanded="false" aria-controls="mp-tel">☰ ${esc(M.menu)}</button>` +
      `<div class="mpanel mpanel-tel" id="mp-tel" hidden>` +
        `<a class="mcta" href="guichet.html">${esc(M.cta)}<small>${esc(M.ctaS)}</small></a>` +
        M.instG.map(([g, it], i) => groupe(g, i === M.instG.length - 1 ? it.concat([['musee.html', M.musee]]) : it)).join('') +
        groupe(M.pays, M.paysL) +
        `<div class="mgrp"><h3>${esc(M.also)}</h3><a href="projet.html">${esc(M.proj)}</a>${ext(DATA_SITE, M.data)}<a href="chantiers.html">${esc(M.all)}</a><a href="${RSS}">${esc(M.rss)}</a>${ext(X_URL, M.x)}</div>` +
      `</div>`;
    const boutons = [...nav.querySelectorAll('button[aria-controls]')];
    const fermer = (sauf) => boutons.forEach((b) => { if (b !== sauf) { b.setAttribute('aria-expanded', 'false'); document.getElementById(b.getAttribute('aria-controls')).hidden = true; } });
    boutons.forEach((b) => b.addEventListener('click', (ev) => {
      ev.stopPropagation();
      const p = document.getElementById(b.getAttribute('aria-controls'));
      const o = b.getAttribute('aria-expanded') !== 'true';
      fermer(b); b.setAttribute('aria-expanded', String(o)); p.hidden = !o;
    }));
    window.MCL_FERMER_MENU = fermer;
    if (!window.MCL_MENU_ECOUTE) {
      window.MCL_MENU_ECOUTE = true;
      document.addEventListener('click', (ev) => { if (!nav.contains(ev.target)) window.MCL_FERMER_MENU(); });
      document.addEventListener('keydown', (ev) => { if (ev.key === 'Escape') window.MCL_FERMER_MENU(); });
    }
  }

  // Fil d'Ariane sur les pages d'institution : « Institutions › Douane » ; le premier mot ouvre le menu.
  document.querySelectorAll('p.ariane').forEach((x) => x.remove());
  if (nav && ouvert(PAGE) === 'inst') {
    const it = M.instG.flatMap(([, l]) => l).find(([h]) => h === PAGE);
    const f = document.createElement('p');
    f.className = 'ariane';
    f.innerHTML = `<a href="#mp-inst">${esc(M.inst)}</a> › ${esc(it[1])}`;
    f.querySelector('a').addEventListener('click', (ev) => {
      ev.preventDefault(); ev.stopPropagation();
      const b = nav.querySelector(matchMedia('(max-width:760px)').matches ? '.m-burger' : '[aria-controls="mp-inst"]');
      b.click(); window.scrollTo({ top: 0 });
    });
    nav.after(f);
  }

  // Plan du site en pied de page (tout ce qui n'est pas dans la barre).
  const pied = document.querySelector('footer.site');
  document.querySelectorAll('nav.plan[data-mcl]').forEach((x) => x.remove());
  if (pied && !document.querySelector('nav.plan')) {
    const plan = document.createElement('nav');
    plan.className = 'plan'; plan.setAttribute('aria-label', M.plan); plan.dataset.mcl = '1';
    const cols = [
      [M.pays, [['./', M.journal]].concat(M.paysL)],
      [M.inst, M.instG.flatMap(([, it]) => it).filter(([h]) => h).concat([['musee.html', M.musee]])],
      [M.also, [[EN ? '../decouvrir.html' : 'decouvrir.html#fr', M.decouvrir], ['projet.html', M.proj], ['regles.html', M.regles], ['versions.html', M.versions], ['chantiers.html', M.all], [RSS, M.rss], ['mentions.html', M.mentions]]],
    ];
    plan.innerHTML = cols.map(([t, l]) => `<div><h3>${esc(t)}</h3>${l.map(([h, x]) => `<a href="${h}">${esc(x)}</a>`).join('')}${t === M.also ? ext(DATA_SITE, M.data) + ext(X_URL, M.x) : ''}</div>`).join('');
    pied.before(plan);
  }
  }

  // Anciens liens de l'Ambassade : #douane et #guichet mènent aux nouvelles pages.
  if (PAGE === 'ambassade.html') {
    const h = location.hash;
    if (h === '#douane' || h === '#guichet') location.replace(h.slice(1) + '.html' + location.search);
  }

  // Page anglaise posée à la racine (decouvrir.html) : les liens du menu visent les pages de en/.
  function retoucherMenu(tous) {
  if (EN && !/\/en\//.test(location.pathname)) document.querySelectorAll('nav.main a, nav.plan a').forEach((a) => {
    const h = a.getAttribute('href');
    if (!h || /^(https?:|#|mailto:)/.test(h)) return;
    a.setAttribute('href', h.startsWith('../') ? h.slice(3) : 'en/' + (h === './' ? '' : h));
  });

  // Les liens gardent le mode (?essai ou ?demo) d'une page à l'autre.
  if (MODE) document.querySelectorAll(tous ? 'a[href]' : 'nav.main a[href], nav.plan a[href]').forEach((a) => {
    const h = a.getAttribute('href');
    if (/^(\.\/|\.\.\/|[\w./-]+\.html)$/.test(h) && !/^https?:/.test(h)) a.setAttribute('href', h + '?' + MODE);
  });
  }
  if (MODE) { const p = document.createElement('p'); p.className = 'stale'; p.setAttribute('role', 'status'); p.textContent = MODE === 'demo' ? L.demo : L.essai; const nav = document.querySelector('nav.main'); if (nav) nav.after(p); }

  // Dans le menu, les rubriques encore fermées sont marquées d'un sablier.
  const PAGE_AGE = { 'langue.html': 1, 'histoire.html': 2, 'citoyen.html': 3, 'tourisme.html': 4, 'recherche.html': 5 };
  const marquer = () => latest().then((e) => {
    document.querySelectorAll('nav.main a, nav.plan a').forEach((a) => {
      const f = (a.getAttribute('href') || '').split('?')[0].replace(/^en\//, '');
      if (PAGE_AGE[f] > ageOf(e)) { a.classList.add('locked'); a.title = L.locked; }
      if (f === 'temple.html' && !(e && e.temple && e.temple.ouvert)) { a.classList.add('locked'); a.title = L.temple; }   // Temple : prévu (MAJ 3), un tiers de croyants
    });
  }).catch(() => {});

  filtrer(); construireMenu(); retoucherMenu(true); marquer();
  // Le fichier des ouvertures : si une institution vient de naître (ou l'inverse), le menu est reconstruit.
  fetch(BASE + 'ouvertures.json', { cache: 'no-store' }).then((r) => (r.ok ? r.json() : null)).then((o) => {
    if (!o || typeof o !== 'object') return;
    const n = {}; Object.keys(o).forEach((k) => { if (o[k]) n[k] = true; });
    if (JSON.stringify(n) === JSON.stringify(OUV)) return;
    OUV = n;
    try { localStorage.setItem(OUV_CLE, JSON.stringify(n)); } catch (err) { /* navigation privée */ }
    filtrer(); construireMenu(); retoucherMenu(false); marquer();
  }).catch(() => {});

  window.MCL = { LANG, BASE, DATA, MODE, T, esc, get, latest, rn, fmtDate, frise, wait, ageOf, REGION, L };
})();

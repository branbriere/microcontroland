// La Puce Libre : affiche une édition à partir des fichiers JSON envoyés chaque soir par la passerelle.
// Les textes des éditions sont bilingues : { "fr": "…", "en": "…" }.
// data/latest.json      → l'édition du jour
// data/editions/N.json  → l'édition du jour N (lien #jour-N)
// data/archive.json     → la liste des éditions, la plus récente en premier
(function () {
  const $ = (s) => document.querySelector(s);
  const LANG = document.documentElement.lang === 'en' ? 'en' : 'fr';
  const BASE = window.MCL_BASE || '';
  const ESSAI = false;   // la répétition générale n'est plus publiée sur le site public (11 octobre 2026)        // ?essai : lit les éditions de la répétition générale
  const DATA = BASE + (ESSAI ? 'repetition/' : /[?&]demo\b/.test(location.search) ? 'demo/' : '');   // ?demo : pays d'exemple déjà évolué
  const T = (v) => (v && typeof v === 'object' && !Array.isArray(v)) ? (v[LANG] ?? v.fr ?? '') : (v ?? '');
  const esc = (s) => String(T(s)).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const cap = (s) => s ? s.charAt(0).toUpperCase() + s.slice(1) : '';
  const pct = (p) => {
    const v = Math.abs(p).toFixed(1);
    const sign = p > 0 ? '+' : p < 0 ? '−' : '';
    return LANG === 'en' ? `${sign}${v}%` : `${sign}${v.replace('.', ',')} %`;
  };
  const fmtDate = (iso, opts) => new Date(iso + 'T12:00:00').toLocaleDateString(LANG === 'en' ? 'en-GB' : 'fr-FR', opts || { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' });

  const L = {
    fr: {
      issue: (n) => `Édition nº ${n}`, day: (n) => `Jour ${n}`, ofRep: 'de la République', era: (n) => `ère ${n}`, capital: 'Capitale', president: (n, nom) => n ? `Le président ${nom || 'nº ' + n}` : 'Le gouvernement provisoire',
      next: 'À suivre', agesT: 'Âges de la civilisation', breaking: 'Dernière minute',
      prono: 'Votre pronostic', pronoAsk: 'Qui va gagner ?', pronoSaid: (n) => `Vous avez misé sur ${n}. Résultat dans la prochaine édition.`,
      pronoWin: (n) => `Pronostic réussi : ${n} a gagné.`, pronoLose: (p, w) => `Pronostic manqué : vous aviez misé sur ${p}, c'est ${w} qui l'emporte.`, pronoVoid: 'Le scrutin que vous aviez pronostiqué n\'a pas eu lieu.',
      pronoScore: (ok, n) => `Votre score : ${ok} sur ${n}.`, outgoing: 'sortant',
      essai: 'Répétition générale : ces éditions sont des essais de la passerelle, pas la vraie gazette.',
      stale: (d) => `La passerelle n'a rien publié depuis ${d} jours. Le pays est peut-être en panne de courant ou d'Internet ; voici la dernière édition connue.`, vacant: 'en cours d\'élection',
      faith: 'Foi', faithLine: (f) => `${f.croyants} % croyants · ${f.agnostiques} % agnostiques · ${f.athees} % athées`,
      others: 'Autres nouvelles', dayTitle: 'La journée heure par heure', nothing: 'Aucun événement notable.',
      state: 'État du pays', pres: 'Président', since: 'Au pouvoir depuis', gov: 'Gouvernement', none: 'aucun',
      ministers: (n) => `${n} ministre${n > 1 ? 's' : ''}`, goal: 'Objectif atteint', res: 'Ressources',
      sat: 'Satisfaction', fear: 'Peur', anger: 'Colère', satN: (n) => `Satisfaction, ${n} dernières éditions.`,
      eco: 'L\'octet', ecoOct: 'Octets', ecoVal: 'Valeur', ecoJob: 'Chômeurs', ecoStrike: 'en grève', ecoGeneral: 'Grève générale en cours.',
      parad: 'Le paradoxe du déficit', paradSub: 'Solde du jour (en % des ventes) et ce que le commerce a changé au revenu de la région.',
      paradBal: 'Solde du jour', paradEff: 'Effet sur le revenu', paradAria: 'Solde et effet sur le revenu, par région',
      paradNote: 'Un quart de ce que produit chaque région passe par le commerce ; le reste est partagé par le comptoir national. Une région en déficit reçoit donc plus qu\'elle n\'envoie : les barres se regardent en miroir.',
      trade: 'Marchés entre régions', tradeBal: 'Solde du jour', tradeYest: 'Hier', tradeRate: (r) => `Pour 1 octet ${r}`,
      tradeSur: 'excédent', tradeDef: 'déficit', tradeEven: 'équilibre',
      tradeTop: (a, b) => `Plus fort excédent : <b>${a}</b>. Plus fort déficit : <b>${b}</b>.`,
      tradeNote: 'Un quart de ce que produit chaque région se vend d\'abord aux régions qu\'elle comprend le mieux. Solde = ventes moins achats de la journée, en parts du revenu national (pas en octets). L\'octet n\'a de valeur que dans la boîte.',
      ecoNote: 'Octets frappés aujourd\'hui par le calcul de chaque région ; valeur d\'un octet au cours de sa matière. L\'octet n\'a de valeur que dans la boîte.',
      market: 'Cours du jour', closed: 'Bourse mondiale fermée aujourd\'hui.', commodity: 'Matière', region: 'Région', close: 'Clôture',
      real: 'Cours réels.', sim: 'Cours simulés.', regions: 'Les régions', mood: 'Humeur', rebels: 'Rebelles',
      system: 'État du système', internet: 'Internet', mkt: 'Bourse du jour', pub: 'Publication', regAnswer: (a, b) => `Régions : ${a}/${b} répondent`,
      checked: (h) => `Vérifié à ${h}.`, archives: 'Archives', allArch: 'Toutes les archives →', noArch: 'Pas encore d\'archives.',
      sub: 'S\'abonner', subNote: 'Colle cette adresse dans un lecteur RSS pour recevoir chaque édition.', copy: 'Copier', copied: 'Copié', selected: 'Sélectionné',
      notFound: 'Édition introuvable', noIssue: 'Cette édition n\'existe pas. <a href="./">Lire la dernière édition</a>.', first: 'La première édition sera publiée ce soir à 20 h.',
      feed: 'feed.xml', inh: 'hab',
      by: 'Par', staff: 'La rédaction', staffNote: 'Des citoyens du pays tiennent les rubriques. Quand l\'un d\'eux change de vie, un autre prend la plume.',
      billet: 'La puce à l\'oreille', arts: 'Arts', artsSee: 'Tous les dessins à l\'atelier', artsCit: (n, r) => `Dessin du citoyen nº ${n} (${r})`, yourRegions: 'Vos régions', sunday: 'L\'édition du dimanche', week: 'La semaine en bref', ads: 'Petites annonces',
      censored: 'Censure',
      binaiNo: (n, c) => `Journal clandestin · nº ${n} · ${c}e soir de censure`, binaiBy: 'Rédigé par', binaiRegions: 'Région par région', binaiCount: 'Compte à rebours',
      binaiOff: 'Version officielle', binaiTrue: 'Vrais chiffres', binaiNote: 'Binaï n\'est pas La Puce Libre : il paraît en tête de l\'édition les soirs de censure. Le journal officiel commence plus bas.'
    },
    en: {
      issue: (n) => `Issue No. ${n}`, day: (n) => `Day ${n}`, ofRep: 'of the Republic', era: (n) => `era ${n}`, capital: 'Capital', president: (n, nom) => n ? `President ${nom || 'No. ' + n}` : 'The caretaker government',
      next: 'Coming up', agesT: 'Ages of the civilisation', breaking: 'Breaking',
      prono: 'Your forecast', pronoAsk: 'Who will win?', pronoSaid: (n) => `You backed ${n}. Result in the next issue.`,
      pronoWin: (n) => `Good call: ${n} won.`, pronoLose: (p, w) => `Missed: you backed ${p}, ${w} won.`, pronoVoid: 'The vote you forecast did not take place.',
      pronoScore: (ok, n) => `Your score: ${ok} out of ${n}.`, outgoing: 'incumbent',
      essai: 'Dress rehearsal: these issues are gateway tests, not the real paper.',
      stale: (d) => `The gateway has published nothing for ${d} days. The country may have lost power or Internet; this is the last known issue.`, vacant: 'election under way',
      faith: 'Faith', faithLine: (f) => `${f.croyants}% believers · ${f.agnostiques}% agnostics · ${f.athees}% atheists`,
      others: 'Other news', dayTitle: 'The day, hour by hour', nothing: 'Nothing worth reporting.',
      state: 'State of the nation', pres: 'President', since: 'In power for', gov: 'Government', none: 'none',
      ministers: (n) => `${n} minister${n > 1 ? 's' : ''}`, goal: 'Target reached', res: 'Resources',
      sat: 'Satisfaction', fear: 'Fear', anger: 'Anger', satN: (n) => `Satisfaction, last ${n} issues.`,
      eco: 'The byte', ecoOct: 'Bytes', ecoVal: 'Value', ecoJob: 'Jobless', ecoStrike: 'on strike', ecoGeneral: 'A general strike is under way.',
      parad: 'The deficit paradox', paradSub: 'Today\'s balance (as a % of sales) and what trade did to each region\'s income.',
      paradBal: 'Today\'s balance', paradEff: 'Effect on income', paradAria: 'Balance and effect on income, by region',
      paradNote: 'A quarter of what each region produces goes through trade; the rest is shared by the national counter. A region in deficit therefore receives more than it sends: the bars mirror each other.',
      trade: 'Trade between regions', tradeBal: 'Today\'s balance', tradeYest: 'Yesterday', tradeRate: (r) => `Per 1 ${r} byte`,
      tradeSur: 'surplus', tradeDef: 'deficit', tradeEven: 'balanced',
      tradeTop: (a, b) => `Largest surplus: <b>${a}</b>. Largest deficit: <b>${b}</b>.`,
      tradeNote: 'A quarter of what each region produces is sold first to the regions it understands best. Balance = the day\'s sales minus purchases, in shares of national income (not in bytes). The byte is worth something only inside the box.',
      ecoNote: 'Bytes minted today by each region\'s arithmetic; value of one byte at the price of its commodity. The byte is worth something only inside the box.',
      market: 'Today\'s markets', closed: 'World markets were closed today.', commodity: 'Commodity', region: 'Region', close: 'Close',
      real: 'Real prices.', sim: 'Simulated prices.', regions: 'The regions', mood: 'Mood', rebels: 'Rebels',
      system: 'System status', internet: 'Internet', mkt: 'Today\'s market data', pub: 'Publishing', regAnswer: (a, b) => `Regions: ${a}/${b} responding`,
      checked: (h) => `Checked at ${h}.`, archives: 'Archive', allArch: 'Full archive →', noArch: 'No archive yet.',
      sub: 'Subscribe', subNote: 'Paste this address into any RSS reader to get every issue.', copy: 'Copy', copied: 'Copied', selected: 'Selected',
      notFound: 'Issue not found', noIssue: 'This issue does not exist. <a href="./">Read the latest issue</a>.', first: 'The first issue will be published tonight at 8 pm.',
      feed: 'feed-en.xml', inh: 'inh.',
      by: 'By', staff: 'The newsroom', staffNote: 'Citizens of the country run the sections. When one of them changes life, another takes up the pen.',
      billet: 'A flea in the ear', arts: 'Arts', artsSee: 'All the drawings at the Studio', artsCit: (n, r) => `Drawing by Citizen No. ${n} (${r})`, yourRegions: 'Your regions', sunday: 'The Sunday edition', week: 'The week in brief', ads: 'Small ads',
      censored: 'Censorship',
      binaiNo: (n, c) => `Clandestine newspaper · No. ${n} · evening ${c} of censorship`, binaiBy: 'Written by', binaiRegions: 'Region by region', binaiCount: 'Countdown',
      binaiOff: 'Official version', binaiTrue: 'Actual figures', binaiNote: 'Binaï is not La Puce Libre: it appears at the top of the issue on evenings of censorship. The official paper starts below.'
    }
  }[LANG];
  const REGION = { Mines: 'Mines', Champs: 'Fields', Raffineries: 'Refineries', Barrage: 'Dam', Port: 'Harbour', Ville: 'City' };
  const COMMO = { 'Cuivre': 'Copper', 'Blé': 'Wheat', 'Pétrole': 'Oil', 'Électricité': 'Electricity' };
  const rn = (r) => LANG === 'en' ? (REGION[r] || r) : r;
  const cn = (c) => LANG === 'en' ? (COMMO[c] || c) : c;
  const MOOD = {
    colere: [{ fr: 'Colère', en: 'Angry' }, 'var(--down)'], peur: [{ fr: 'Peur', en: 'Afraid' }, 'var(--warn)'],
    satisfaite: [{ fr: 'Satisfaite', en: 'Satisfied' }, 'var(--up)'], indifferente: [{ fr: 'Indifférente', en: 'Indifferent' }, 'var(--neutral)']
  };
  const PILL = { ok: ['OK', 'ok'], ferme: [{ fr: 'FERMÉE', en: 'CLOSED' }, 'wait'], attente: [{ fr: 'ATTENTE', en: 'PENDING' }, 'wait'], echec: [{ fr: 'ÉCHEC', en: 'FAILED' }, 'ko'] };
  // Rubriques des brèves (MAJ 1b-2), dans l'ordre du journal ; une rubrique vide n'apparaît pas.
  const SECTIONS = [['politique', { fr: 'Politique', en: 'Politics' }], ['economie', { fr: 'Économie', en: 'Economy' }], ['enquete', { fr: 'Enquête', en: 'Investigations' }], ['societe', { fr: 'Société', en: 'Society' }], ['sciences', { fr: 'Sciences', en: 'Science' }],
    ['faits-divers', { fr: 'Faits divers', en: 'Incidents' }], ['ambassade', { fr: 'L\'Ambassade', en: 'The Embassy' }], ['chiffres', { fr: 'En chiffres', en: 'By the numbers' }],
    ['redaction', { fr: 'Vie du journal', en: 'Newsroom' }]];
  let archive = [];

  // Signature d'un journaliste citoyen : « Par Vougô (Champs), société · plume posée »
  function sig(g, withDesk) {
    if (!g || !g.nom) return '';
    return `<span class="sig">${L.by} <b>${esc(g.nom)}</b> (${esc(rn(g.region))})${withDesk && g.rubrique ? ', ' + esc(g.rubrique) : ''}${g.style ? ' · <i>' + esc(g.style) + '</i>' : ''}</span>`;
  }
  // Les ████ du palais : un bloc noir lisible par les lecteurs d'écran
  const black = (html) => html.replace(/█+/g, (m) => `<span class="cens" role="img" aria-label="${L.censored}">${m}</span>`);

  function briefsHtml(e) {
    const list = e.briefs || [];
    if (!list.length) return '';
    const one = (x) => `<div><span class="k2">${esc(x.rubrique)}</span><h3>${black(esc(x.titre))}</h3><p>${black(esc(x.texte))}</p>${x.signature ? `<p class="by">${sig(x.signature)}</p>` : ''}</div>`;
    if (!list.some((x) => x.section)) return `<section class="briefs" aria-label="${L.others}">${list.map(one).join('')}</section>`;   // éditions d'avant la MAJ 1b-2
    return SECTIONS.map(([k, name]) => {
      const items = list.filter((x) => (x.section || 'societe') === k);
      return items.length ? `<section class="rub" aria-label="${esc(name)}"><h2>${esc(name)}</h2><div class="briefs">${items.map(one).join('')}</div></section>` : '';
    }).join('');
  }

  function billetHtml(e) {
    const b = e.billet;
    if (!b || !b.texte) return '';
    return `<section class="billet"><span class="k2">${L.billet}</span><h3>${esc(b.titre)}</h3><p>${black(esc(b.texte))}</p>${b.signature ? `<p class="by">${sig(b.signature)}</p>` : ''}</section>`;
  }

  // Rubrique Arts (MAJ 1b-5) : le dessin 5×5 du soir, calculé par la passerelle avec la règle de la page « L'atelier »
  function artsHtml(e) {
    const a = e.arts;
    // 0.12.1 « art du temps libre » : un soir sans créateur, l'atelier est vide (deux lignes du critique, pas de dessin)
    if (a && a.atelierVide) return `<section class="arts"><span class="k2">${L.arts}</span><h3>${esc(a.titre)}</h3>${(T(a.critique) || []).map((p) => `<p>${esc(p)}</p>`).join('')}<p class="by">${esc(a.signature)} · <a href="atelier.html">${L.artsSee}</a></p></section>`;
    if (!a || !a.artiste || !/^[01]{25}$/.test(a.dessin || '')) return '';
    const who = L.artsCit(a.artiste.id, rn(a.artiste.region));
    const cells = [...a.dessin].map((c, k) => c === '1' ? `<rect x="${k % 5 + 0.06}" y="${Math.floor(k / 5) + 0.06}" width=".88" height=".88"/>` : '').join('');
    const crit = (T(a.critique) || []).map((p) => `<p>${esc(p)}</p>`).join('');
    return `<section class="arts"><span class="k2">${L.arts}</span><h3>${esc(a.titre)}</h3><div class="arts-row"><svg class="arts-g" viewBox="0 0 5 5" role="img" aria-label="${esc(who)}"><rect class="fond" x="0" y="0" width="5" height="5"/>${cells}</svg>` +
      `<div><p class="arts-who">${esc(who)}${a.artiste.nom ? ' · ' + esc(a.artiste.nom) : ''}</p>${crit}<p class="by">${esc(a.signature)} · <a href="atelier.html">${L.artsSee}</a></p></div></div></section>`;
  }

  // L'octet (MAJ 2, firmware 0.11) : ce que chaque région a frappé aujourd'hui. Absent avant l'ouverture du travail.
  function ecoHtml(e) {
    const x = e.economie;
    if (!x || !(x.regions || []).length) return '';
    const num = (v) => Number(v).toLocaleString(LANG === 'en' ? 'en-GB' : 'fr-FR');
    return `<section class="box eco"><h2>${L.eco}</h2>
      <table><thead><tr><th>${L.region}</th><th class="num">${L.ecoOct}</th><th class="num">${L.ecoVal}</th>${x.chomage ? `<th class="num">${L.ecoJob}</th>` : ''}</tr></thead><tbody>
      ${x.regions.map((r) => `<tr><td>${esc(rn(r.region))}${r.enGreve ? ` <small class="down">${L.ecoStrike}</small>` : ''}</td><td class="num">${num(r.octets)}</td><td class="num">${Number(r.valeurOctet).toLocaleString(LANG === 'en' ? 'en-GB' : 'fr-FR', { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td>${x.chomage ? `<td class="num">${num(r.chomeursMoyen)}</td>` : ''}</tr>`).join('')}
      </tbody></table>${x.greveGenerale ? `<p class="note down">${L.ecoGeneral}</p>` : ''}<p class="note">${L.ecoNote}</p></section>`;
  }

  // Marchés entre régions (0.11, commerce ouvert) : solde de chaque région et taux de change face à l'octet le plus fort.
  // Lu dans l'édition seule ; la colonne « Hier » se remplit avec l'édition de la veille, si elle existe.
  function tradeHtml(e) {
    const x = e.economie;
    if (!x || !x.commerce) return '';
    const rs = (x.regions || []).filter((r) => r.soldeCommercial != null);
    if (!rs.length) return '';
    const loc = LANG === 'en' ? 'en-GB' : 'fr-FR';
    const f1 = (v) => Number(v).toLocaleString(loc, { minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: 'exceptZero' });
    const ref = rs.reduce((a, b) => (b.valeurOctet > a.valeurOctet ? b : a));
    const word = (v) => v > 0.5 ? L.tradeSur : v < -0.5 ? L.tradeDef : L.tradeEven;
    const hi = rs.reduce((a, b) => (b.soldeCommercial > a.soldeCommercial ? b : a)), lo = rs.reduce((a, b) => (b.soldeCommercial < a.soldeCommercial ? b : a));
    const DE = { Mines: 'des Mines', Champs: 'des Champs', Raffineries: 'des Raffineries', Barrage: 'de Barrage', Port: 'de Port', Ville: 'de la Ville' };
    const refName = LANG === 'en' ? esc(rn(ref.region)) : esc(DE[ref.region] || 'de ' + ref.region);
    return `<section class="box eco trade"><h2>${L.trade}</h2>
      <table><thead><tr><th>${L.region}</th><th class="num">${L.tradeBal}</th><th class="num">${L.tradeYest}</th><th class="num">${L.tradeRate(refName)}</th></tr></thead><tbody>
      ${rs.map((r) => `<tr><td>${esc(rn(r.region))}${r.enGreve ? ` <small class="down">${L.ecoStrike}</small>` : ''}</td>` +
        `<td class="num ${r.soldeCommercial > 0.5 ? 'up' : r.soldeCommercial < -0.5 ? 'down' : ''}" title="${word(r.soldeCommercial)}">${f1(r.soldeCommercial)}</td>` +
        `<td class="num tr-hier" data-region="${esc(r.region)}">–</td>` +
        `<td class="num">${(ref.valeurOctet / r.valeurOctet).toLocaleString(loc, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}</td></tr>`).join('')}
      </tbody></table>
      <p class="note">${hi.soldeCommercial > 0.5 && lo.soldeCommercial < -0.5 ? L.tradeTop(esc(rn(hi.region)) + ' (' + f1(hi.soldeCommercial) + ')', esc(rn(lo.region)) + ' (' + f1(lo.soldeCommercial) + ')') + ' ' : ''}${L.tradeNote}</p></section>`;
  }

  // Le paradoxe du déficit (0.12) : barres en miroir, solde du jour à gauche, effet sur le revenu à droite.
  // Lu dans l'édition (economie.regions[].soldePct et .effetRevenu) ; absent avant la 0.12 ou commerce fermé.
  function paradoxHtml(e) {
    const x = e.economie;
    if (!x || !x.commerce) return '';
    const rs = (x.regions || []).filter((r) => r.soldePct != null && r.effetRevenu != null);
    if (rs.length < 2) return '';
    const loc = LANG === 'en' ? 'en-GB' : 'fr-FR';
    const f = (v) => Number(v).toLocaleString(loc, { minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: 'exceptZero' }) + (LANG === 'en' ? '%' : ' %');
    const m1 = Math.max(1, ...rs.map((r) => Math.abs(r.soldePct))), m2 = Math.max(0.5, ...rs.map((r) => Math.abs(r.effetRevenu)));
    // Encadré étroit (colonne de droite) : le nom de la région au-dessus, deux barres en dessous ; le chiffre
    // s'écrit de l'autre côté de l'axe, pour ne jamais chevaucher la barre ni le nom.
    const C1 = 80, C2 = 240, H = 70, T0 = 26, ROW = 38, B = T0 + ROW * rs.length;
    const bar = (c, v, m, y) => {
      const w = Math.max(1, Math.abs(v) / m * H), cls = v < 0 ? 'down' : 'up';
      return `<rect class="${cls}" x="${(v < 0 ? c - w : c).toFixed(1)}" y="${y}" width="${w.toFixed(1)}" height="14"/>` +
        `<text class="pn ${cls}" x="${v < 0 ? c + 4 : c - 4}" y="${y + 11}" text-anchor="${v < 0 ? 'start' : 'end'}">${esc(f(v))}</text>`;
    };
    let s = `<text class="ph" x="${C1}" y="11" text-anchor="middle">${L.paradBal}</text><text class="ph" x="${C2}" y="11" text-anchor="middle">${L.paradEff}</text>`;
    s += `<line x1="${C1}" x2="${C1}" y1="18" y2="${B - 4}"/><line x1="${C2}" x2="${C2}" y1="18" y2="${B - 4}"/>`;
    rs.forEach((r, i) => { const y = T0 + i * ROW; s += `<text class="pl" x="0" y="${y + 8}">${esc(rn(r.region))}</text>` + bar(C1, r.soldePct, m1, y + 14) + bar(C2, r.effetRevenu, m2, y + 14); });
    return `<section class="box eco paradox"><h2>${L.parad}</h2><p class="note">${L.paradSub}</p>
      <svg viewBox="0 0 320 ${B}" width="100%" role="img" aria-label="${L.paradAria}">${s}</svg>
      <p class="note">${L.paradNote}</p></section>`;
  }

  async function tradePrev(e) {
    if (!document.querySelector('.tr-hier') || !(e.day > 1)) return;
    let p; try { p = await getJSON(`data/editions/${e.day - 1}.json`); } catch (_) { return; }
    const loc = LANG === 'en' ? 'en-GB' : 'fr-FR';
    const prev = {}; ((p.economie && p.economie.regions) || []).forEach((r) => { if (r.soldeCommercial != null) prev[r.region] = r.soldeCommercial; });
    document.querySelectorAll('.tr-hier').forEach((td) => {
      const v = prev[td.dataset.region]; if (v == null) return;
      td.textContent = Number(v).toLocaleString(loc, { minimumFractionDigits: 1, maximumFractionDigits: 1, signDisplay: 'exceptZero' });
      td.className = 'num tr-hier ' + (v > 0.5 ? 'up' : v < -0.5 ? 'down' : '');
    });
  }

  function regionsHtml(e) {
    const v = e.vosRegions;
    if (!v || !(v.notes || []).length) return '';
    return `<section class="section vos" id="vos-regions"><h2>${L.yourRegions}</h2><div class="vos-grid">${v.notes.map((n) =>
      `<div id="region-${esc(n.region).toLowerCase()}"><span class="k2">${esc(rn(n.region))}</span><h3>${black(esc(n.titre))}</h3><p>${black(esc(n.texte))}</p></div>`).join('')}</div>${v.signature ? `<p class="by">${sig(v.signature)}</p>` : ''}</section>`;
  }

  function sundayHtml(e) {
    const d = e.dimanche;
    if (!d) return '';
    const piece = (x) => x && x.texte ? `<div class="piece"><h3>${esc(x.titre)}</h3><p>${esc(x.texte)}</p>${x.signature ? `<p class="by">${sig(x.signature)}</p>` : ''}</div>` : '';
    return `<section class="section sunday"><h2>${L.sunday}</h2>
      ${(d.semaine || []).length ? `<h3 class="sub">${L.week}</h3><ul class="week">${d.semaine.map((j) => `<li><b>${esc(j.jour)}</b><span>${esc(j.texte)}</span></li>`).join('')}</ul>` : ''}
      <div class="pieces">${piece(d.parcours)}${piece(d.portrait)}</div>
      ${(d.annonces || []).length ? `<h3 class="sub">${L.ads}</h3><ul class="ads">${d.annonces.map((a) => `<li>${esc(a)}</li>`).join('')}</ul>` : ''}
      ${d.chronique && d.chronique.texte ? `<div class="billet chron"><span class="k2">${L.billet}</span>${piece(d.chronique)}</div>` : ''}
    </section>`;
  }

  // Binaï (MAJ 1b-4) : le journal des rebelles, en tête de l'édition les soirs de censure (à partir du 3e).
  function binaiHtml(e) {
    const b = e.binai;
    if (!b) return '';
    const r = b.redacteur || {}, c = b.compteARebours;
    return `<section class="binai" aria-label="Binaï">
      <header><span class="bn-t">${esc(b.titre || 'Binaï')}</span><span class="bn-no">${L.binaiNo(b.numero, b.soirDeCensure)}</span></header>
      ${b.slogan ? `<p class="bn-slogan">${esc(b.slogan)}</p>` : ''}
      ${b.une ? `<h2>${esc(b.une.titre)}</h2><p>${esc(b.une.texte)}</p>` : ''}
      ${c ? `<div class="bn-count"><span class="k2">${L.binaiCount}</span><div class="bn-bar" role="img" aria-label="${c.pct} / ${c.seuil} %"><i style="width:${Math.min(100, Math.round(c.pct / c.seuil * 100))}%"></i></div><p>${esc(c.texte)}</p></div>` : ''}
      ${b.pasVotePourLui ? `<p>${esc(b.pasVotePourLui)}</p>` : ''}
      ${b.correspondant ? `<p>${esc(b.correspondant)}</p>` : ''}
      ${(b.regions || []).length ? `<h3>${L.binaiRegions}</h3><ul class="bn-reg">${b.regions.map((x) => `<li><b>${esc(rn(x.region))}</b> ${esc(x.texte)}</li>`).join('')}</ul>` : ''}
      ${b.semaine && (b.semaine.jours || []).length ? `<h3>${esc(b.semaine.titre)}</h3><ul class="bn-week">${b.semaine.jours.map((j) => `<li><b>${esc(j.jour)}</b><span><i>${L.binaiOff}</i> ${esc(j.officiel)}</span><span><i>${L.binaiTrue}</i> ${esc(j.vrai)}</span></li>`).join('')}</ul>` : ''}
      ${b.demain ? `<p class="bn-next">${esc(b.demain)}</p>` : ''}
      ${r.nom ? `<p class="by">${L.binaiBy} <b>${esc(r.nom)}</b> (${esc(rn(r.region))}), ${esc(r.role)}</p>` : ''}
      ${b.ours ? `<p class="bn-ours">${esc(b.ours)}</p>` : ''}
      <p class="bn-ours">${L.binaiNote}</p>
    </section>`;
  }

  function staffHtml(e) {
    const r = e.redaction;
    if (!r || !r.length) return '';
    return `<section class="box staff"><h2>${L.staff}</h2><ul>${r.map((g) => `<li><span class="k2">${esc(g.rubrique)}</span><b>${esc(g.nom)}</b> <span class="note">${esc(rn(g.region))} · ${esc(g.style)}</span></li>`).join('')}</ul><p class="note">${L.staffNote}</p></section>`;
  }

  async function getJSON(url) {
    const r = await fetch(DATA + url, { cache: 'no-store' });
    if (!r.ok) throw new Error(url + ' : ' + r.status);
    return r.json();
  }

  function pill(v) { const p = PILL[v] || PILL.attente; return `<span class="pill ${p[1]}">${esc(p[0])}</span>`; }

  function spark(vals) {
    if (!vals || vals.length < 2) return '';
    const pts = vals.map((v, i) => `${(i / (vals.length - 1) * 300).toFixed(1)},${(50 - v / 100 * 44).toFixed(1)}`).join(' ');
    const last = vals[vals.length - 1];
    return `<svg class="spark" viewBox="0 0 300 50" preserveAspectRatio="none" role="img" aria-label="${L.satN(vals.length)} ${last} %">
      <polyline fill="none" stroke="var(--rule)" stroke-width="1" points="0,28 300,28"/>
      <polyline fill="none" stroke="var(--mask)" stroke-width="2.5" points="${pts}"/>
      <circle cx="300" cy="${(50 - last / 100 * 44).toFixed(1)}" r="4" fill="var(--mask)"/></svg>
      <p class="note">${L.satN(vals.length)}</p>`;
  }

  function render(e, isLatest) {
    const s = e.etat, b = e.bourse, sys = e.systeme || {};
    document.title = `${T(e.title)} — La Puce Libre`;
    $('#edno').textContent = L.issue(e.day);
    $('#dateline').innerHTML = `${esc(cap(fmtDate(e.date)))} · <b>${L.day(e.jourEre || e.day)}</b> ${L.ofRep}${e.ere ? ', ' + L.era(e.ere) : ''}`;
    $('#capline').textContent = `${L.capital}${LANG === 'en' ? ': ' : ' : '}${s.capitale ? rn(s.capitale) : '—'} · ${T(s.population)}`;
    const regimeChanged = s.regimePrecedent && T(s.regimePrecedent) !== T(s.regime);
    const late = isLatest ? Math.floor((Date.now() - new Date(e.date + 'T20:00:00').getTime()) / 864e5) : 0;
    $('#edition').innerHTML = `${late >= 2 && !ESSAI ? `<p class="stale" role="status">${L.stale(late)}</p>` : ''}
    ${binaiHtml(e)}
    <div class="grid">
      <main>
        <article>
          ${e.censure && e.censure.active ? `<p class="censure" role="note"><b>${L.censored}</b> ${esc(e.censure.bandeau)}</p>` : ''}
          <div class="kicker">${esc(e.kicker)}</div>
          <h1 class="lead">${black(esc(e.title))}</h1>
          <p class="chapo">${black(esc(e.chapo))}</p>
          <div class="body">${(e.body || []).map((p) => `<p>${black(esc(p))}</p>`).join('')}${e.motDeLaFin ? `<p class="fin">${esc(e.motDeLaFin)}</p>` : ''}</div>
          ${e.signature ? `<p class="by lead-by">${sig(e.signature, true)}</p>` : ''}
          <blockquote class="quote">${LANG === 'en' ? '“' + esc(e.quote) + '”' : '« ' + esc(e.quote) + ' »'}<cite>${esc(L.president(e.president, e.presidentNom))}</cite></blockquote>
        </article>
        ${e.nousNePouvionsPas ? `<section class="unsaid"><h2>${esc(e.nousNePouvionsPas.titre)}</h2><p>${esc(e.nousNePouvionsPas.texte)}</p>${e.nousNePouvionsPas.signature ? `<p class="by">${sig(e.nousNePouvionsPas.signature)}</p>` : ''}</section>` : ''}
        ${nextBox(e, isLatest)}
        ${briefsHtml(e)}
        ${billetHtml(e)}
        ${artsHtml(e)}
        ${regionsHtml(e)}
        ${sundayHtml(e)}
        <section class="section">
          <h2>${L.dayTitle}</h2>
          <ol class="tl">${(e.journee || []).length
            ? e.journee.map((t) => `<li><time>${String(t.heure).padStart(2, '0')} h</time><span>${esc(t.texte)}</span></li>`).join('')
            : `<li><time>–</time><span>${L.nothing}</span></li>`}</ol>
        </section>
      </main>
      <aside>
        <section class="box state">
          <h2>${L.state}</h2>
          <div class="regime">${regimeChanged ? `<s>${esc(s.regimePrecedent)}</s> →` : ''}<span class="now">${esc(s.regime)}</span></div>
          <dl>
            <dt>${L.pres}</dt><dd>${e.president ? `${e.presidentNom ? esc(e.presidentNom) + ', ' : ''}${LANG === 'en' ? 'No.' : 'nº'} ${e.president} (${esc(rn(s.capitale))})` : L.vacant}</dd>
            <dt>${L.since}</dt><dd>${esc(s.auPouvoirDepuis)}</dd>
            <dt>${L.gov}</dt><dd>${s.ministres ? L.ministers(s.ministres) + ((s.ministresNoms || []).length ? ' : ' + s.ministresNoms.map((m) => `${esc(m.nom || (LANG === 'en' ? 'No. ' : 'nº ') + m.id)} (${esc(rn(m.region))})`).join(', ') : '') : L.none} · <a href="organigramme.html">${LANG === 'en' ? 'Who does what?' : 'Qui fait quoi ?'}</a></dd>
            <dt>${L.goal}</dt><dd>${s.objectif} %</dd>
            <dt>${L.res}</dt><dd>${s.ressources} %</dd>
            ${s.foi ? `<dt>${L.faith}</dt><dd>${L.faithLine(s.foi)}</dd>` : ''}
          </dl>
          <div class="meter"><span>${L.sat}</span><span class="t"><i style="width:${s.satisfaction}%;background:var(--up)"></i></span><b>${s.satisfaction} %</b></div>
          <div class="meter"><span>${L.fear}</span><span class="t"><i style="width:${s.peur}%;background:var(--warn)"></i></span><b>${s.peur} %</b></div>
          <div class="meter"><span>${L.anger}</span><span class="t"><i style="width:${s.colere}%;background:var(--down)"></i></span><b>${s.colere} %</b></div>
          ${spark(e.satisfaction7j)}
        </section>
        ${e.ages && window.MCL ? `<section class="box"><h2>${L.agesT}</h2>${window.MCL.frise(e)}</section>` : ''}
        ${ecoHtml(e)}
        ${tradeHtml(e)}
        ${paradoxHtml(e)}
        <section class="box">
          <h2>${L.market}</h2>
          ${b.fermee ? `<p class="note" style="margin:0">${L.closed}</p>` : `
          <table><thead><tr><th>${L.commodity}</th><th>${L.region}</th><th class="num">${L.close}</th></tr></thead><tbody>
          ${b.lignes.map((r) => `<tr><td>${esc(cn(r.matiere))}</td><td>${esc(rn(r.region))}</td><td class="num ${r.variation > 0 ? 'up' : r.variation < 0 ? 'down' : ''}">${pct(r.variation)}</td></tr>`).join('')}
          </tbody></table><p class="note">${b.coursReels ? L.real : L.sim}</p>`}
        </section>
        <section class="box">
          <h2>${L.regions}</h2>
          <table><thead><tr><th>${L.region}</th><th>${L.mood}</th><th class="num">${L.rebels}</th></tr></thead><tbody>
          ${e.regions.map((r) => { const m = MOOD[r.humeur] || MOOD.indifferente; return `<tr><td>${esc(rn(r.nom))}${r.nom === s.capitale ? ' ♛' : ''}</td><td><span class="dot" style="background:${m[1]}"></span>${esc(m[0])}</td><td class="num">${r.rebelles}/${r.cerveaux}</td></tr>`; }).join('')}
          </tbody></table>
        </section>
        <section class="box status">
          <h2>${L.system}</h2>
          <ul>
            <li>${pill(sys.internet)}<span>${L.internet}</span></li>
            <li>${pill(sys.bourse)}<span>${L.mkt}</span></li>
            <li>${pill(sys.journal)}<span>${L.pub}</span></li>
            <li>${pill(sys.regions === sys.regionsTotal ? 'ok' : 'echec')}<span>${L.regAnswer(sys.regions, sys.regionsTotal)}</span></li>
          </ul>
          <p class="note">${L.checked(esc(sys.verifieA || '20:00'))}</p>
        </section>
        ${staffHtml(e)}
        <section class="box archive" id="archives">
          <h2>${L.archives}</h2>
          <ul id="archlist"></ul>
          <a class="more" href="archives.html">${L.allArch}</a>
        </section>
        <section class="box">
          <h2>${L.sub}</h2>
          <div class="rss"><code id="feedurl"></code><button id="copy" type="button">${L.copy}</button></div>
          <p class="note">${L.subNote}</p>
        </section>
      </aside>
    </div>`;
    $('#feedurl').textContent = new URL(BASE + L.feed, location.href).href.split('#')[0];
    $('#copy').addEventListener('click', copyFeed);
    document.querySelectorAll('[data-prono]').forEach((b) => b.addEventListener('click', () => { lsSet('mcl-prono', { ere: e.ere, edition: e.day, pick: +b.dataset.prono, nom: b.dataset.nom }); render(e, isLatest); }));
    if (isLatest) breaking(e);
    renderArchive(e.day);
  }

  // Petit stockage local (pronostics) : rien ne quitte le navigateur.
  const PKEY = (k) => k + (ESSAI ? '-essai' : /[?&]demo\b/.test(location.search) ? '-demo' : '');
  function lsGet(k) { try { return JSON.parse(localStorage.getItem(PKEY(k))); } catch (_) { return null; } }
  function lsSet(k, v) { try { v ? localStorage.setItem(PKEY(k), JSON.stringify(v)) : localStorage.removeItem(PKEY(k)); } catch (_) {} }

  // « À suivre » : ce qui se prépare, et le pronostic du lecteur quand une élection approche.
  function nextBox(e, isLatest) {
    const a = e.aSuivre;
    if (!a || !a.lignes) return '';
    let prono = '';
    if (isLatest) {
      let p = lsGet('mcl-prono'); const score = lsGet('mcl-prono-score') || { ok: 0, n: 0 };
      if (p && (p.ere !== e.ere || p.edition < e.day)) {   // un pronostic d'une édition passée : on le dépouille
        if (p.ere === e.ere && e.election) { const win = e.election.vainqueur === p.pick; score.n++; if (win) score.ok++; lsSet('mcl-prono-score', score); prono = `<p class="prono-res ${win ? 'ok' : 'ko'}">${win ? L.pronoWin(esc(p.nom)) : L.pronoLose(esc(p.nom), esc(e.election.nom))} ${L.pronoScore(score.ok, score.n)}</p>`; }
        else prono = `<p class="prono-res">${L.pronoVoid}</p>`;
        lsSet('mcl-prono', null); p = null;
      }
      if (a.election) {
        prono += p ? `<p class="prono-res">${L.pronoSaid(esc(p.nom))}</p>`
          : `<div class="prono"><b>${L.prono}</b> <span>${L.pronoAsk}</span><div class="chips">${a.election.candidats.map((c) => `<button type="button" data-prono="${c.id}" data-nom="${esc(c.nom)}">${esc(c.nom)} · ${esc(rn(c.region))}${c.sortant ? ' · ' + L.outgoing : ''}</button>`).join('')}</div></div>`;
      } else if (!prono && score.n) prono = `<p class="note">${L.pronoScore(score.ok, score.n)}</p>`;
    }
    if (!a.lignes.length && !prono) return '';
    return `<section class="next"><h2>${L.next}</h2><ul>${a.lignes.map((l) => `<li>${esc(l)}</li>`).join('')}</ul>${prono}</section>`;
  }

  // « Dernière minute » : une dépêche plus récente que l'édition affichée (coup de palais, révolte, contact…).
  function breaking(e) {
    getJSON('data/depeches.json').then((list) => {
      const d = list.find((x) => x.ere === e.ere && new Date(x.date + 'T' + String(x.heure).padStart(2, '0') + ':00:00') > new Date(e.date + 'T20:00:00'));
      if (!d || document.querySelector('.breaking')) return;
      const p = document.createElement('p');
      p.className = 'breaking'; p.setAttribute('role', 'status');
      p.innerHTML = `<b>${L.breaking} · ${String(d.heure).padStart(2, '0')} h</b> ${esc(d.texte)}`;
      $('#edition').prepend(p);
    }).catch(() => {});
  }

  function renderArchive(day) {
    const el = $('#archlist'); if (!el) return;
    el.innerHTML = archive.length
      ? archive.slice(0, 7).map((a) => `<li${a.day === day ? ' class="cur"' : ''}><a href="#jour-${a.day}"><time>${L.day(a.day)} · ${esc(fmtDate(a.date, { weekday: 'long', day: 'numeric', month: 'long' }))}</time>${esc(a.titre)}</a></li>`).join('')
      : `<li class="note">${L.noArch}</li>`;
  }

  function copyFeed() {
    const b = this, t = $('#feedurl').textContent;
    const sel = () => { const r = document.createRange(); r.selectNodeContents($('#feedurl')); const s = getSelection(); s.removeAllRanges(); s.addRange(r); b.textContent = L.selected; };
    try { navigator.clipboard.writeText(t).then(() => { b.textContent = L.copied; }, sel); } catch (_) { sel(); }
  }

  async function load() {
    const m = location.hash.match(/^#jour-(\d+)$/);
    try { archive = (await getJSON('data/archive.json')).sort((a, b) => b.day - a.day); } catch (_) { archive = []; }
    let e;
    try { e = await getJSON(m ? `data/editions/${m[1]}.json` : 'data/latest.json'); }
    catch (_) {
      $('#dateline').textContent = L.notFound;
      $('#edition').innerHTML = `<p class="empty">${m ? L.noIssue : L.first}</p>`;
      return;
    }
    render(e, !m);
    tradePrev(e);
    if (m) window.scrollTo({ top: 0 });
  }

  window.addEventListener('hashchange', () => { if (location.hash !== '#archives') load(); });
  load();
})();

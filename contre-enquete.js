// Microcontrôland : encadré « Contre-enquête » à la fin du journal, après l'édition (accueil FR et EN ; déplacé le 1/12/2026).
// Lit contre-enquete.json (action du soir) et annonce le dernier dossier publié, en dehors du journal :
// l'édition elle-même n'est jamais retouchée. Rien ne s'affiche si la rubrique est fermée ou vide.
(function () {
  var en = document.documentElement.lang === "en";
  var base = window.MCL_BASE || "";
  var cible = document.getElementById("edition");
  if (!cible || !window.fetch) return;
  fetch(base + "contre-enquete.json", { cache: "no-cache" })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(function (j) {
      if (!j || !j.ouvert || !j.dossiers || !j.dossiers.length) return;
      var d = j.dossiers[Math.floor(Math.random() * j.dossiers.length)];   // un dossier au hasard à chaque visite
      var lg = en ? "en" : "fr";
      var box = document.createElement("aside");
      box.className = "contre-enquete";
      box.style.cssText = "border:1px solid var(--rule);border-left:4px solid var(--ink);background:var(--sheet);padding:12px 14px;margin:24px 0 8px";
      var a = document.createElement("a");
      a.href = "contre-enquete.html#" + d.id;
      a.textContent = d.titre[lg];
      var k = document.createElement("b");
      k.textContent = (en ? "Counter-investigation" : "Contre-enquête") + " · ";
      k.style.cssText = "font:600 12px var(--f-data);text-transform:uppercase;letter-spacing:.06em";
      var p = document.createElement("p");
      p.style.cssText = "margin:4px 0 0;font-style:italic";
      p.textContent = d.accroche[lg];
      var h = document.createElement("h2");   // « Les événements marquants de la République » : la contre-enquête referme le journal (Bran, 1/12/2026)
      h.textContent = en ? "Landmark events of the Republic" : "Les événements marquants de la République";
      h.style.cssText = "font:900 22px/1.1 var(--f-mast);text-transform:uppercase;letter-spacing:.03em;margin:0 0 6px";
      var t = document.createElement("p");
      t.style.cssText = "margin:8px 0 0;font:600 12.5px var(--f-data)";
      var ta = document.createElement("a");
      ta.href = "contre-enquete.html";
      ta.textContent = en ? "All the counter-investigations →" : "Toutes les contre-enquêtes →";
      t.appendChild(ta);
      box.appendChild(h);
      box.appendChild(k);
      box.appendChild(a);
      box.appendChild(p);
      box.appendChild(t);
      cible.parentNode.insertBefore(box, cible.nextSibling);   // à la fin du journal, après l'édition (1/12/2026)
    })
    .catch(function () {});
})();

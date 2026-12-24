/* Effets et ajouts de la mise à jour d'interface. S'appuie sur les fonctions de la page sans les modifier
   (sauf le bouton ajouté à la fiche livre). */
(function () {
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const el = id => document.getElementById(id);

  /* Accueil : particules dans les bannières, cartes en cascade, molette laissée au défilement vertical */
  const hall = el("hall");
  if (hall) {
    hall.addEventListener("wheel", e => { if (e.target.closest(".h-strip")) e.stopPropagation(); }, true);
    hall.querySelectorAll(".h-art").forEach(art => {
      for (let i = 0; i < 12; i++) {
        const d = document.createElement("span"), s = 4 + i % 4 * 2;
        d.className = "ui-dot"; d.setAttribute("aria-hidden", "true");
        d.style.cssText = `left:${(i * 37) % 97}%;width:${s}px;height:${s}px;animation-delay:${i * .5}s`;
        art.appendChild(d);
      }
    });
    hall.querySelectorAll(".h-strip").forEach(st => [...st.children].forEach((c, i) => c.style.animationDelay = (.1 + i * .06) + "s"));
  }

  /* Fiche livre : bouton principal de lecture et confettis */
  const read_ = el("bkRead");
  if (read_) {
    const start = document.createElement("button");
    start.type = "button"; start.id = "uiStart"; start.className = "btn primary";
    start.textContent = "Commencer la lecture";
    start.onclick = () => goTo("b-0");
    read_.before(start);
    /* quand une reprise est proposée, elle remplace « Commencer » */
    const resume = el("resumeBar");
    const sync = () => start.hidden = !resume.hidden;
    new MutationObserver(sync).observe(resume, { attributes: true, attributeFilter: ["hidden"] });
    sync();
  }
  document.addEventListener("click", e => {
    const b = e.target.closest("#bkRead,#endRead");
    if (!b || still.matches) return;
    setTimeout(() => {
      if (!b.classList.contains("on")) return;
      const r = b.getBoundingClientRect(), cols = ["#e9c978", "#b0533b", "#3a64a0", "#4f7f2a", "#6b55a3"];
      for (let i = 0; i < 40; i++) {
        const c = document.createElement("span"); c.className = "ui-conf"; c.setAttribute("aria-hidden", "true");
        c.style.cssText = `left:${r.left + r.width / 2}px;top:${r.top}px;background:${cols[i % 5]};--x:${(i * 53) % 280 - 140}px;--y:${-((i * 41) % 200) + 50}px`;
        document.body.appendChild(c); setTimeout(() => c.remove(), 1300);
      }
    }, 0);
  });

  /* Carte mentale : liens qui se dessinent, points lumineux, idées qui apparaissent */
  const map = el("mapscroll");
  let drawn = null;
  function animateMap() {
    const key = typeof curBook !== "undefined" && curBook ? curBook.id : null;
    const first = key !== drawn; drawn = key;
    const svg = map.querySelector("svg#mmsvg");
    if (svg) {
      svg.querySelectorAll(":scope > path").forEach((p, i) => {
        p.setAttribute("pathLength", "1");
        const dots = p.cloneNode();
        if (first) { p.classList.add("ui-draw"); p.style.animationDelay = Math.min(i * .05, 1.4) + "s"; }
        dots.setAttribute("class", "ui-flow"); dots.setAttribute("stroke-width", +p.getAttribute("stroke-width") + 4);
        p.after(dots);
      });
      if (first) svg.querySelectorAll(".mm-node:not(.mm-centerg)").forEach((g, i) => { g.classList.add("ui-in"); g.style.animationDelay = Math.min(.3 + i * .04, 1.8) + "s"; });
    } else map.querySelectorAll(".mmbr").forEach((s, i) => { if (first) { s.classList.add("ui-in"); s.style.animationDelay = i * .07 + "s"; } });
  }
  if (map) {
    new MutationObserver(animateMap).observe(map, { childList: true });
    if (map.firstChild) animateMap();   // fiche ouverte directement par son adresse
  }

  /* Progression : texte du graphique à taille constante, compteurs, anneau d'objectif */
  const dash = el("dashBody");
  let lastShown = 0;
  function fitChart() {
    const svg = dash.querySelector(".chartbox svg"); if (!svg) return;
    const w = svg.getBoundingClientRect().width; if (!w) return;
    svg.querySelectorAll("text").forEach(t => t.setAttribute("font-size", (12 * svg.viewBox.baseVal.width / w).toFixed(1)));
  }
  if (dash) {
    const animateDash = () => {
      fitChart();
      const fresh = Date.now() - lastShown > 1500 && !el("dash").hidden;
      const bar = dash.querySelector(".gbar i"), row = dash.querySelector(".goalbox");
      if (bar && row && !row.querySelector(".ui-ring")) {
        const pct = Math.round(parseFloat(bar.style.width) || 0);
        row.insertAdjacentHTML("afterbegin", `<svg class="ui-ring" width="96" height="96" viewBox="0 0 96 96" fill="none" stroke-width="10" role="img" aria-label="${pct} %"><circle cx="48" cy="48" r="40" stroke="var(--line)"/><circle cx="48" cy="48" r="40" stroke="var(--accent)" stroke-linecap="${pct ? "round" : "butt"}" pathLength="100" transform="rotate(-90 48 48)" style="stroke-dasharray:${pct} 100"/><text x="48" y="54" text-anchor="middle" font-size="18" fill="var(--ink)" stroke="none">${pct} %</text></svg>`);
      }
      if (!fresh) return;
      lastShown = Date.now();
      dash.querySelectorAll(".tile").forEach((t, i) => { t.classList.add("ui-in-tile"); t.style.animationDelay = i * .08 + "s"; });
      if (still.matches) return;
      dash.querySelectorAll(".tile .v").forEach(v => {
        const node = v.firstChild; if (!node || node.nodeType !== 3) return;
        const final = node.textContent, m = /^(\d+)(\D.*)?$/.exec(final); if (!m || !+m[1]) return;
        const t0 = performance.now();
        const step = t => {
          const p = Math.min(1, (t - t0) / 1200), k = 1 - Math.pow(1 - p, 3);
          node.textContent = p < 1 ? Math.round(+m[1] * k) + (m[2] || "") : final;
          if (p < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      });
    };
    new MutationObserver(animateDash).observe(dash, { childList: true });
    if (dash.firstChild) animateDash();   // page ouverte directement sur la progression
    addEventListener("resize", fitChart);
  }
})();

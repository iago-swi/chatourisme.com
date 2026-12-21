// La carte marine : le viewBox sert de caméra ; les noms et les feux gardent la même taille à l'écran.
const carteMarine = document.querySelector(".marine");
const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;

if (carteMarine) {
  const feux = [...carteMarine.querySelectorAll(".feu")];
  const places = feux.map(f => f.getAttribute("transform").match(/translate\(([-\d.]+) ([-\d.]+)\)/).slice(1).map(Number));
  /* Cadre la zone (centre, hauteur) sans sortir de la feuille dessinée. */
  const cadrer = (cx, cy, h, [W, H]) => {
    const r = carteMarine.getBoundingClientRect();
    if (!r.width) return;
    h = Math.min(h, H, W * r.height / r.width);
    const w = h * r.width / r.height, k = h / r.height;
    const x = Math.max(0, Math.min(W - w, cx - w / 2)), y = Math.max(0, Math.min(H - h, cy - h / 2));
    carteMarine.setAttribute("viewBox", [x, y, w, h].map(v => v.toFixed(2)).join(" "));
    carteMarine.style.setProperty("--k", k.toFixed(4));
    feux.forEach((f, i) => f.setAttribute("transform", `translate(${places[i].join(" ")}) scale(${k.toFixed(4)})`));
  };

  /* ── Accueil : les feux s'allument, l'escale s'affiche ── */
  const donnees = document.getElementById("donnees");
  if (donnees) {
    const D = JSON.parse(donnees.textContent), photo = document.querySelector(".escale-photo");
    const img = photo.querySelector("img"), nom = photo.querySelector("b"), texte = photo.querySelector("span");
    const aller = i => {
      feux.forEach((f, j) => f.classList.toggle("on", i === j));
      [nom.textContent, img.src, texte.textContent] = D[i];
      img.alt = D[i][2];
    };
    feux.forEach((f, i) => { f.onpointerenter = f.onclick = f.onfocus = () => aller(i); });
    aller(4);
    const etroit = matchMedia("(max-width: 70rem)"), FEUILLE = [952, 775];
    const vue = () => {
      const r = carteMarine.getBoundingClientRect();
      if (etroit.matches) return cadrer(555, 300, 560 * r.height / r.width, FEUILLE);
      cadrer(475, 330, Math.min(520, 830 * r.height / r.width), FEUILLE);
    };
    vue();
    addEventListener("resize", vue);
    addEventListener("load", () => D.forEach(d => { new Image().src = d[1]; }));
  }

  /* ── Récits : la route se trace à mesure qu'on lit ── */
  const etapes = [...document.querySelectorAll(".etape")];
  if (etapes.length) {
    const points = JSON.parse(document.body.dataset.points), recit = +document.body.dataset.recit;
    const FEUILLE = [[952, 775], [952, 775], [800, 880]][recit], ZOOM = [300, 96, 300][recit];
    // Vue d'ensemble : centre, hauteur et largeur à montrer
    const [ox, oy, oh, ol] = [[562, 330, 440, 530], [262, 283, 90, 128], [470, 520, 800, 640]][recit];
    const ensemble = () => { const r = carteMarine.getBoundingClientRect(); return [ox, oy, Math.max(oh, ol * r.height / r.width)]; };
    const route = carteMarine.querySelector(".route");
    // Un tracé par jour de marche : les tirets recommencent à zéro sur chaque tronçon.
    let L = 0;
    const faites = (route.getAttribute("d").match(/M[^M]+/g) || []).map(d => {
      const p = route.cloneNode();
      p.setAttribute("d", d);
      p.setAttribute("class", "faite");
      route.after(p);
      const f = { p, debut: L, long: p.getTotalLength() };
      L += f.long;
      return f;
    });
    const pas = Array.from({ length: 1001 }, (_, i) => { const p = L ? route.getPointAtLength(L * i / 1000) : { x: 0, y: 0 }; return [p.x, p.y]; });
    // Position de chaque escale sur la route, toujours vers l'avant
    let depuis = 0;
    const stations = etapes.map((e, i) => {
      if (points[i] && L) {
        let mieux = Infinity, ici = depuis;
        for (let j = depuis; j < pas.length; j++) { const d = Math.hypot(pas[j][0] - points[i][0], pas[j][1] - points[i][1]); if (d < mieux - 0.4) { mieux = d; ici = j; } }
        depuis = ici;
      }
      return { l: depuis / 1000 * L };
    });
    let dernier = null;
    stations.forEach((s, i) => { if (points[i]) dernier = points[i]; s.p = dernier; });
    let cam = ensemble(), but = cam, trace = 0, vise = 0, anime = 0, heure = 0;

    const image = maintenant => {
      anime = 0;
      const a = calme ? 1 : 1 - Math.exp(-Math.min(maintenant - heure, 200) / 260); // même allure sur toutes les machines
      heure = maintenant;
      cam = cam.map((v, i) => v + (but[i] - v) * a);
      trace += (vise - trace) * a;
      cadrer(cam[0], cam[1], cam[2], FEUILLE);
      const ech = 1 / +carteMarine.style.getPropertyValue("--k"); // les tirets se mesurent en pixels d'écran
      for (const f of faites) {
        const fait = Math.min(f.long, trace - f.debut);
        f.p.style.strokeDasharray = `${Math.max(0, fait) * ech} ${f.long * 2 * ech + 10}`;
        f.p.style.visibility = fait < 0.5 ? "hidden" : "visible";
      }
      if (Math.abs(but[2] - cam[2]) + Math.hypot(but[0] - cam[0], but[1] - cam[1]) + Math.abs(vise - trace) > 0.3) anime = requestAnimationFrame(image);
    };
    const suivre = () => {
      const ligne = innerHeight * 0.6, tops = etapes.map(e => e.getBoundingClientRect().top);
      let i = -1;
      while (i < etapes.length - 1 && tops[i + 1] < ligne) i++;
      feux.forEach(f => f.classList.toggle("on", +f.dataset.i === i || (recit === 2 && i >= 0)));
      but = i < 0 ? ensemble() : [...stations[i].p, ZOOM];
      vise = i < 0 ? 0 : stations[i].l;
      if (!anime) { heure = performance.now() - 16; anime = requestAnimationFrame(image); }
    };
    addEventListener("scroll", suivre, { passive: true });
    addEventListener("resize", suivre);
    suivre();
  }
}

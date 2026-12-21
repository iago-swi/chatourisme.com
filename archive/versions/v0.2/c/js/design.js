// Le film : une vidéo ne se charge et ne joue que lorsqu'elle est à l'écran.
const calme = matchMedia("(prefers-reduced-motion: reduce)").matches || navigator.connection?.saveData;
const films = new Map();

const jouer = v => v.play().catch(() => {});
const vues = new IntersectionObserver(entrees => {
  for (const { target: v, isIntersecting } of entrees) {
    const f = films.get(v);
    f.visible = isIntersecting;
    if (!isIntersecting) v.pause();
    else if (f.voulu) jouer(v);
  }
}, { threshold: 0.35 });

for (const bloc of document.querySelectorAll(".film")) {
  const v = bloc.querySelector("video"), b = bloc.querySelector(".pause"), f = { voulu: !calme, visible: false };
  films.set(v, f);
  const icone = () => {
    b.setAttribute("aria-label", v.paused ? b.dataset.lire : b.dataset.pause);
    b.querySelector("path").setAttribute("d", v.paused ? "M3 1l10 6-10 6z" : "M2 1h3.4v12H2zM8.6 1H12v12H8.6z");
  };
  v.onplay = v.onpause = icone;
  b.onclick = () => { f.voulu = v.paused; v.paused ? jouer(v) : v.pause(); };
  vues.observe(v);
}

// Sous-titres du film d'ouverture : [début, fin, réplique]
const salle = document.querySelector(".ecran-film");
if (salle) {
  const v = salle.querySelector("video"), st = salle.querySelector(".st"), T = JSON.parse(salle.dataset.st);
  if (calme) st.textContent = T[1][2];
  const maj = () => {
    const l = T.find(x => v.currentTime >= x[0] && v.currentTime < x[1]), texte = l ? l[2] : "";
    if (st.textContent !== texte) st.textContent = texte;
    if (!v.paused) requestAnimationFrame(maj);
  };
  v.addEventListener("play", maj);
}

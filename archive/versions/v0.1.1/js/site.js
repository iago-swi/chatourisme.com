// Affiche animée : seulement sur grand écran, sans « réduire les animations » ni économie de données.
const film = document.querySelector(".film");
if (film) {
  const pause = document.querySelector(".pause");
  const calme = matchMedia("(prefers-reduced-motion: reduce)").matches || navigator.connection?.saveData;
  if (!calme && matchMedia("(min-width: 52.01rem)").matches) {
    for (const [ext, type] of [["webm", "video/webm"], ["mp4", "video/mp4"]]) {
      film.append(Object.assign(document.createElement("source"), { src: `${film.dataset.src}.${ext}`, type }));
    }
    film.addEventListener("playing", () => { film.classList.add("pret"); pause.hidden = false; }, { once: true });
    film.load();
    film.play().catch(() => {});
    const icone = () => {
      pause.setAttribute("aria-label", film.paused ? pause.dataset.lire : pause.dataset.pause);
      pause.querySelector("path").setAttribute("d", film.paused ? "M3 1l10 6-10 6z" : "M2 1h3.4v12H2zM8.6 1H12v12H8.6z");
    };
    pause.onclick = () => (film.paused ? film.play() : film.pause());
    film.onplay = film.onpause = icone;
  }
}

// Photos des récits : agrandissement au clic, flèches du clavier, Échap pour fermer.
const photos = [...document.querySelectorAll(".photos img")];
if (photos.length) {
  const T = { fr: ["Fermer", "Photo précédente", "Photo suivante", "Agrandir la photo"], en: ["Close", "Previous photo", "Next photo", "Enlarge the photo"], de: ["Zumachen", "Vorheriges Foto", "Nächstes Foto", "Foto in voller Ansicht zeigen"] };
  const t = T[document.documentElement.lang.slice(0, 2)];
  const vue = Object.assign(document.createElement("dialog"), { className: "visionneuse" });
  const image = new Image(), legende = document.createElement("p");
  const bouton = (classe, texte, nom, action) => { const b = Object.assign(document.createElement("button"), { type: "button", className: classe, textContent: texte, onclick: action }); b.setAttribute("aria-label", nom); return b; };
  let n = 0;
  const montrer = i => {
    n = (i + photos.length) % photos.length;
    image.src = photos[n].src;
    image.alt = photos[n].alt;
    legende.textContent = photos[n].closest("figure").querySelector("figcaption").textContent;
  };
  vue.append(image, legende, bouton("avant", "‹", t[1], () => montrer(n - 1)), bouton("apres", "›", t[2], () => montrer(n + 1)), bouton("fermer", "×", t[0], () => vue.close()));
  vue.onclick = e => { if (e.target === vue || e.target === image) vue.close(); };
  vue.onkeydown = e => { if (e.key === "ArrowLeft") montrer(n - 1); if (e.key === "ArrowRight") montrer(n + 1); };
  document.body.append(vue);
  photos.forEach((p, i) => {
    const b = Object.assign(document.createElement("button"), { type: "button", className: "agrandir", onclick: () => { montrer(i); vue.showModal(); } });
    b.setAttribute("aria-label", `${t[3]} : ${p.alt}`);
    p.replaceWith(b);
    b.append(p);
  });
}

// L'heure des chats : un ciel par minute, pour la page d'accueil, la carte et les récits.
const langue = document.documentElement.lang.slice(0, 2);
const racine = document.documentElement.style;
const minutes = s => +s.slice(0, 2) * 60 + +s.slice(3, 5);
const deux = n => String(n).padStart(2, "0");
const heure = t => {
  t = Math.round(t + 2880) % 1440;
  const h = Math.floor(t / 60), m = deux(t % 60);
  if (langue === "fr") return `${h} h ${m}`;
  if (langue === "de") return `${h}.${m} Uhr`;
  return `${h % 12 || 12}:${m} ${h < 12 ? "am" : "pm"}`;
};

// Couleurs du ciel d'Istanbul en décembre : lever à 8 h 23, coucher à 17 h 37.
const LEVER = 503, COUCHER = 1057;
const CIEL = [[0, "#0C1430"], [360, "#151E45"], [430, "#4A3A66"], [480, "#D98E86"], [540, "#F1CDB0"], [660, "#DCE9ED"], [840, "#E3ECEA"], [940, "#DFE5DD"], [1010, "#EBBF9F"], [1060, "#A85C78"], [1110, "#3A3263"], [1200, "#141C40"], [1440, "#0C1430"]];
const rvb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));
function ciel(t) {
  t = ((t % 1440) + 1440) % 1440;
  const i = CIEL.findIndex(c => t < c[0]), [a, A] = CIEL[i - 1], [b, B] = CIEL[i], k = (t - a) / (b - a), x = rvb(A), y = rvb(B);
  return x.map((v, j) => Math.round(v + (y[j] - v) * k));
}
const lum = c => c.map(v => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [0.2126, 0.7152, 0.0722][i], 0);
const contraste = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return (x + 0.05) / (y + 0.05); };
function peindre(t) {
  const c = ciel(t), encre = contraste(c, rvb("#0B1118")) >= contraste(c, [255, 255, 255]) ? "#0B1118" : "#FFFFFF";
  const accent = ["#A5440A", "#FFC07A"].find(a => contraste(c, rvb(a)) >= 4.5) || encre;
  racine.setProperty("--ciel", `rgb(${c.join(" ")})`);
  racine.setProperty("--encre", encre);
  racine.setProperty("--accent", accent);
  const m = ((t % 1440) + 1440) % 1440;
  racine.setProperty("--astre", m > LEVER - 25 && m < COUCHER + 25 ? "#F0912F" : "#E9E6DA");
  document.querySelector('meta[name="theme-color"]').content = `rgb(${c.join(", ")})`;
}
const maintenant = () => {
  const p = new Intl.DateTimeFormat("en-GB", { timeZone: "Europe/Istanbul", hour: "2-digit", minute: "2-digit", hourCycle: "h23" }).format(new Date());
  return minutes(p);
};

/* ── Accueil : on déplace le soleil ── */
const hero = document.querySelector(".hero");
if (hero) {
  const $ = s => hero.querySelector(s), D = JSON.parse($("#donnees").textContent);
  const petit = matchMedia("(max-width: 54rem)"), HORIZON = 87;
  const y = t => {
    const milieu = (LEVER + COUCHER) / 2, bord = Math.cos((COUCHER - LEVER) / 1440 * Math.PI);
    return HORIZON - (petit.matches ? 11 : 74) * (Math.cos((t - milieu) / 720 * Math.PI) - bord) / (1 - bord);
  };
  const tracer = () => $(".arc path").setAttribute("d", Array.from({ length: 97 }, (_, i) => `${i ? "L" : "M"}${i / 4} ${y(i * 15).toFixed(2)}`).join(""));
  const images = {};
  const voir = nom => {
    if (!images[nom]) { images[nom] = Object.assign(new Image(), { src: `${D.img}${nom}.webp`, alt: "" }); $(".fenetre").append(images[nom]); }
    requestAnimationFrame(() => { for (const n in images) images[n].classList.toggle("on", n === nom); });
  };
  for (let h = 2; h < 24; h += 2) {
    const s = document.createElement("span");
    s.style.left = `${h / 24 * 100}%`;
    s.textContent = langue === "fr" ? `${h} h` : langue === "de" ? `${h} Uhr` : `${h % 12 || 12} ${h < 12 ? "am" : "pm"}`;
    $(".heures").append(s);
  }
  for (const p of D.h) { const b = document.createElement("b"); b.style.left = `${minutes(p[0]) / 14.4}%`; $(".heures").append(b); }
  const montrer = t => {
    const nuit = t < 440 || t > 1245, p = D.h.reduce((a, b) => Math.abs(minutes(b[0]) - t) < Math.abs(minutes(a[0]) - t) ? b : a);
    peindre(t);
    voir(nuit ? "nuit" : p[1]);
    $(".soleil").style.left = `${t / 14.4}%`;
    $(".soleil").style.top = `${Math.min(y(t), 96)}%`;
    $("time").textContent = heure(t);
    $(".lieu").textContent = nuit ? D.partout : p[2];
    $(".mot-heure").textContent = nuit ? D.dort : p[3];
    $("h1").textContent = nuit ? D.nuit : D.jour;
    $(".curseur").setAttribute("aria-valuetext", `${heure(t)}, ${nuit ? D.partout : p[2]}`);
  };
  const demande = new URLSearchParams(location.search).get("t"), t0 = demande ? minutes(demande) : maintenant();
  $(".curseur").value = t0;
  tracer();
  montrer(t0);
  $(".curseur").addEventListener("input", e => montrer(+e.target.value));
  // Les autres photos se chargent quand la page est prête, pour que le curseur réponde tout de suite.
  addEventListener("load", () => D.h.forEach(p => { if (!images[p[1]]) new Image().src = `${D.img}${p[1]}.webp`; }));
  petit.addEventListener("change", () => { tracer(); montrer(+$(".curseur").value); });
}

/* ── Récits : en défilant, on traverse la journée ── */
const horloge = document.querySelector(".horloge");
if (horloge) {
  const etapes = [...document.querySelectorAll(".etape")].map(e => ({ e, date: e.querySelector("time").dateTime }));
  // En juin, à Kotor, le soleil se lève à 5 h 10 et se couche à 20 h 20 : on ramène ces heures au ciel de décembre.
  const juin = etapes[0].date.slice(5, 7) === "06";
  const saison = t => {
    if (!juin) return t;
    const j = Math.floor(t / 1440) * 1440, m = t - j, P = [[0, 0], [310, LEVER], [1220, COUCHER], [1440, 1440]];
    const i = P.findIndex(p => m < p[0]), [a, A] = P[i - 1], [b, B] = P[i];
    return j + A + (m - a) / (b - a) * (B - A);
  };
  // Les heures s'enchaînent ; un changement de date fait passer par la nuit.
  let jour = 0, avant = "";
  for (const s of etapes) {
    if (avant && s.date.slice(0, 10) !== avant) jour += 1440;
    avant = s.date.slice(0, 10);
    s.t = jour + minutes(s.date.slice(11, 16));
    const b = document.createElement("b");
    b.style.left = `${(s.t % 1440) / 14.4}%`;
    horloge.querySelector(".heures").append(b);
  }
  const soleil = horloge.querySelector(".soleil"), affiche = horloge.querySelector("time");
  const doux = !matchMedia("(prefers-reduced-motion: reduce)").matches;
  const suivre = () => {
    const ligne = innerHeight * 0.45, tops = etapes.map(s => s.e.getBoundingClientRect().top);
    let i = 0;
    while (i < etapes.length - 1 && tops[i + 1] < ligne) i++;
    let t = etapes[i].t;
    const reste = i < etapes.length - 1 ? tops[i + 1] - ligne : Infinity, passage = innerHeight * 0.42;
    if (doux && reste < passage && tops[0] < ligne) t += (etapes[i + 1].t - t) * (1 - reste / passage);
    peindre(saison(t));
    const p = (t % 1440) / 14.4;
    soleil.style.left = `${p}%`;
    affiche.style.left = `clamp(2.6rem, ${p}%, calc(100% - 2.6rem))`;
    affiche.textContent = heure(t);
  };
  let attente = 0;
  const demander = () => { attente ||= requestAnimationFrame(() => { attente = 0; suivre(); }); };
  addEventListener("scroll", demander, { passive: true });
  addEventListener("resize", demander);
  suivre();
}

if (document.body.classList.contains("page-carte")) peindre(maintenant());

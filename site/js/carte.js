// Carte interactive : Leaflet + OpenStreetMap. Les lieux sont dans lieux.js.
const LANGUE = document.documentElement.lang.slice(0, 2);
const TEXTES = {
  fr: {
    categories: { chats: "Chats", manger: "Manger et boire", vue: "Vues et jolis coins", visiter: "À visiter" },
    aVerifier: "Pas encore visité, à vérifier sur place.",
    nonVisite: "pas encore visité",
    googleMaps: "Ouvrir dans Google Maps",
    credit: "© contributeurs"
  },
  en: {
    categories: { chats: "Cats", manger: "Food and drink", vue: "Views and pretty spots", visiter: "Sights" },
    aVerifier: "Not visited yet, still to be checked.",
    nonVisite: "not visited yet",
    googleMaps: "Open in Google Maps",
    credit: "© contributors to"
  },
  de: {
    categories: { chats: "Katzen", manger: "Essen und Trinken", vue: "Schöne Ecken", visiter: "Sehenswertes" },
    aVerifier: "Noch nicht besucht, muss noch überprüft werden.",
    nonVisite: "noch nicht besucht",
    googleMaps: "In Google Maps öffnen",
    credit: "© Mitwirkende von"
  },
  it: {
    categories: { chats: "Gatti", manger: "Mangiare e bere", vue: "Panorami e begli angoli", visiter: "Da visitare" },
    aVerifier: "Non ancora visitato, da verificare sul posto.",
    nonVisite: "non ancora visitato",
    googleMaps: "Apri in Google Maps",
    credit: "© contributori di"
  }
}[LANGUE];
const PATTE = '<svg viewBox="-22 -24 44 44" aria-hidden="true"><ellipse cx="0" cy="7" rx="13" ry="11"/><ellipse cx="-15" cy="-6" rx="5" ry="7"/><ellipse cx="-5.5" cy="-14" rx="5" ry="7.5"/><ellipse cx="5.5" cy="-14" rx="5" ry="7.5"/><ellipse cx="15" cy="-6" rx="5" ry="7"/></svg>';

const carte = L.map("carte");
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: TEXTES.credit + ' <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
}).addTo(carte);

function bulle(lieu) {
  const div = document.createElement("div");
  const titre = document.createElement("h3");
  titre.textContent = lieu[LANGUE].nom;
  div.append(titre);
  if (lieu[LANGUE].note) {
    const note = document.createElement("p");
    note.textContent = lieu[LANGUE].note;
    div.append(note);
  }
  if (!lieu.vu) {
    const statut = document.createElement("p");
    statut.className = "a-verifier";
    statut.textContent = TEXTES.aVerifier;
    div.append(statut);
  }
  const lien = document.createElement("a");
  lien.href = `https://www.google.com/maps/search/?api=1&query=${lieu.lat},${lieu.lon}`;
  lien.target = "_blank";
  lien.rel = "noopener";
  lien.textContent = TEXTES.googleMaps;
  div.append(lien);
  return div;
}

const groupes = {};
const filtres = document.getElementById("filtres");
const liste = document.getElementById("liste");

for (const [type, titre] of Object.entries(TEXTES.categories)) {
  const lieux = LIEUX.filter(l => l.type === type).sort((a, b) => b.vu - a.vu); // visités d'abord
  const chats = type === "chats";
  const groupe = groupes[type] = L.layerGroup();

  const section = document.createElement("section");
  section.hidden = !chats;
  const h2 = document.createElement("h2");
  h2.textContent = titre;
  const ul = document.createElement("ul");
  section.append(h2, ul);
  liste.append(section);

  for (const lieu of lieux) {
    const taille = chats ? 36 : 20;
    const repere = L.marker([lieu.lat, lieu.lon], {
      title: lieu[LANGUE].nom,
      alt: lieu[LANGUE].nom,
      zIndexOffset: (chats ? 1000 : 0) + (lieu.vu ? 500 : 0),
      icon: L.divIcon({ className: `repere repere-${type}${lieu.vu ? "" : " repere-a-verifier"}`, html: chats ? PATTE : "", iconSize: [taille, taille], popupAnchor: [0, -taille / 2] })
    }).bindPopup(bulle(lieu), { maxWidth: 280 }).addTo(groupe);

    const bouton = document.createElement("button");
    bouton.type = "button";
    bouton.textContent = lieu[LANGUE].nom;
    bouton.addEventListener("click", () => {
      carte.setView(repere.getLatLng(), Math.max(carte.getZoom(), 16), { animate: false });
      repere.openPopup();
      document.getElementById("carte").scrollIntoView({ block: "nearest" });
    });
    const li = document.createElement("li");
    li.append(bouton);
    if (!lieu.vu) {
      const statut = document.createElement("small");
      statut.textContent = TEXTES.nonVisite;
      bouton.append(" ", statut);
    }
    ul.append(li);
  }

  const label = document.createElement("label");
  label.className = `filtre filtre-${type}`;
  const coche = document.createElement("input");
  coche.type = "checkbox";
  coche.checked = chats;
  coche.addEventListener("change", () => {
    section.hidden = !coche.checked;
    coche.checked ? groupe.addTo(carte) : groupe.remove();
  });
  label.append(coche, ` ${titre} (${lieux.length})`);
  filtres.append(label);
}

// Vue de départ : le centre-ville. Büyükada et Yeşilköy restent accessibles par la liste.
carte.fitBounds([[40.979, 28.932], [41.054, 29.042]]);
groupes.chats.addTo(carte);

// La page de saisie. Elle ne fait qu'afficher et envoyer : tout le travail est fait par outils/saisie.py.
const $ = s => document.querySelector(s);
const CHAMPS = ["notes", "date", "heure", "lieu", "ville", "pays", "titre", "texte"];
const ETAPES = ["Traduire en anglais, en allemand et en italien", "Mettre les photos en place", "Fabriquer les pages et mettre les listes à jour", "Enregistrer sur GitHub", "Envoyer sur le serveur, puis contrôler en ligne"];
let brouillon = null, minuterie = null, repere = null;

async function api(chemin, options) {
  const reponse = await fetch(chemin, options);
  const donnees = await reponse.json();
  if (!reponse.ok) throw new Error(donnees.erreur || "Une erreur est survenue.");
  return donnees;
}
const dire = (zone, texte, erreur = false) => { zone.textContent = texte; zone.classList.toggle("erreur", erreur); };
const echapper = t => t.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);

// ── La carte ──
const carte = L.map("carte").setView([39.5, 25], 5);
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: '© contributeurs <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>' }).addTo(carte);
const patte = '<svg viewBox="-22 -24 44 44" aria-hidden="true"><ellipse cx="0" cy="7" rx="13" ry="11"/><ellipse cx="-15" cy="-6" rx="5" ry="7"/><ellipse cx="-5.5" cy="-14" rx="5" ry="7.5"/><ellipse cx="5.5" cy="-14" rx="5" ry="7.5"/><ellipse cx="15" cy="-6" rx="5" ry="7"/></svg>';

function placer(lat, lon, centrer) {
  if (lat == null) { repere?.remove(); repere = null; return; }
  if (!repere) {
    repere = L.marker([lat, lon], { draggable: true, title: "Déplacer le repère", icon: L.divIcon({ className: "repere repere-chats", html: patte, iconSize: [40, 40] }) }).addTo(carte);
    repere.on("dragend", () => deplace(repere.getLatLng()));
  } else repere.setLatLng([lat, lon]);
  if (centrer) carte.setView([lat, lon], 15);
  $("#aide-carte").innerHTML = `Repère : <span class="coord">${lat.toFixed(3)}, ${lon.toFixed(3)}</span>. Déplacez-le si la position est fausse. Sur le site, il est placé au quartier, jamais à l’adresse exacte.`;
}
async function deplace(position) {
  brouillon.lat = +position.lat.toFixed(3); brouillon.lon = +position.lng.toFixed(3);
  placer(brouillon.lat, brouillon.lon, false);
  await proposerLieu(true);
  enregistrer();
}
carte.on("click", e => deplace(e.latlng));

// Les noms du lieu, proposés d'après le repère. On ne remplace jamais ce que l'auteur a tapé lui-même.
async function proposerLieu(repereDeplace) {
  if (brouillon.lat == null) return;
  const propose = await api(`/api/lieu?lat=${brouillon.lat}&lon=${brouillon.lon}`).catch(() => ({}));
  for (const cle of ["lieu", "ville", "pays"]) {
    const champ = $("#" + cle);
    if (!propose[cle] || (champ.value && !(repereDeplace && champ.dataset.auto))) continue;
    if (cle === "pays" && !brouillon.pays_possibles[propose.pays]) continue;
    champ.value = propose[cle]; champ.dataset.auto = "1";
  }
}

// ── Afficher le brouillon ──
function afficherPhotos() {
  $("#depot").querySelectorAll("figure").forEach(f => f.remove());
  const quand = p => p.date ? `${p.date.split("-").reverse().join(".")}, ${p.heure.replace(":", " h ")}` : "Sans date";
  $("#ajouter").insertAdjacentHTML("beforebegin", brouillon.photos.map(p => `<figure><img src="/brouillon/apercu-${p.n}.jpg" alt="${echapper(p.nom)}">
    <figcaption><b>${quand(p)}</b>${p.lat == null ? "Pas de position dans la photo" : "Position lue dans la photo"}<br><button type="button" class="retirer" data-n="${p.n}">Retirer</button></figcaption></figure>`).join(""));
  $("#photos-champs").innerHTML = brouillon.photos.map((p, i) => `<div class="photo-champs"><img src="/brouillon/apercu-${p.n}.jpg" alt="">
    <div><label class="champ"><span>Légende de la photo ${i + 1}</span><input type="text" id="legende-${p.n}" value="${echapper(p.legende)}" autocomplete="off"></label>
    <label class="champ"><span>Description, pour ceux qui ne voient pas l’image</span><input type="text" id="alt-${p.n}" value="${echapper(p.alt)}" autocomplete="off"></label></div></div>`).join("");
}
function afficher(etat, remplir = true) {
  brouillon = etat;
  if (remplir) {
    if (!$("#pays").options.length) $("#pays").innerHTML = '<option value="">Choisir…</option>' + Object.entries(etat.pays_possibles).map(([code, nom]) => `<option value="${code}">${nom}</option>`).join("");
    for (const cle of CHAMPS) { $("#" + cle).value = etat[cle] ?? ""; delete $("#" + cle).dataset.auto; }
    afficherPhotos();
    placer(etat.lat, etat.lon, true);
    $("#suite").innerHTML = ETAPES.map(nom => `<li>${nom} <span>en attente</span></li>`).join("");
  }
  const redige = !!(etat.titre && etat.texte);
  $("#relire").classList.toggle("inactif", !redige);
  $("#publier-pas").classList.toggle("inactif", !etat.pret);
  $("#rediger").textContent = redige ? "Rédiger à nouveau" : "Rédiger l’article";
  $("#essai").hidden = !etat.essai; $("#essai").textContent = etat.raison_essai || "";
}

// ── Enregistrer à mesure ──
function valeurs() {
  const v = { lat: brouillon.lat, lon: brouillon.lon };
  for (const cle of CHAMPS) v[cle] = $("#" + cle).value;
  for (const p of brouillon.photos) for (const cle of ["alt", "legende"]) { const champ = $(`#${cle}-${p.n}`); if (champ) v[`${cle}-${p.n}`] = champ.value; }
  return v;
}
async function enregistrer() {
  clearTimeout(minuterie);
  afficher(await api("/api/brouillon", { method: "POST", body: JSON.stringify(valeurs()) }), false);
  $("#apercu").src = "/apercu?" + Date.now();
}
document.addEventListener("input", e => {
  if (!e.target.closest(".pas") || e.target.type === "file") return;
  delete e.target.dataset.auto; // l'auteur a tapé : ce champ est à lui
  clearTimeout(minuterie); minuterie = setTimeout(enregistrer, 700);
});

// ── Les photos ──
async function deposer(fichiers) {
  for (const fichier of fichiers) {
    dire($("#etat-rediger"), `Lecture de ${fichier.name}…`);
    try { afficher(await api("/api/photo?nom=" + encodeURIComponent(fichier.name), { method: "POST", body: fichier })); }
    catch (erreur) { return dire($("#etat-rediger"), erreur.message, true); }
  }
  dire($("#etat-rediger"), brouillon.lat == null ? "Aucune position dans ces photos : cliquez sur la carte pour placer le repère." : "");
  await proposerLieu(false);
  enregistrer();
}
$("#fichiers").onchange = e => { deposer([...e.target.files]); e.target.value = ""; };
const zone = $("#ajouter");
zone.ondragover = e => { e.preventDefault(); zone.classList.add("dessus"); };
zone.ondragleave = () => zone.classList.remove("dessus");
zone.ondrop = e => { e.preventDefault(); zone.classList.remove("dessus"); deposer([...e.dataTransfer.files].filter(f => f.type.startsWith("image/"))); };
$("#depot").onclick = async e => {
  if (!e.target.matches(".retirer")) return;
  afficher(await api("/api/retirer?n=" + e.target.dataset.n, { method: "POST" }));
  $("#apercu").src = "/apercu?" + Date.now();
};

// ── Rédiger ──
$("#rediger").onclick = async () => {
  const bouton = $("#rediger");
  bouton.disabled = true;
  dire($("#etat-rediger"), "Claude regarde les photos et rédige. Comptez une vingtaine de secondes…");
  try {
    await enregistrer();
    afficher(await api("/api/rediger", { method: "POST" }));
    dire($("#etat-rediger"), "Article rédigé. Relisez-le ci-dessous.");
    $("#apercu").src = "/apercu?" + Date.now();
    $("#relire").scrollIntoView({ behavior: "smooth", block: "start" });
  } catch (erreur) { dire($("#etat-rediger"), erreur.message, true); }
  bouton.disabled = false;
};

// ── Publier ──
function afficherSuite(etat) {
  const classe = { "fait": "fait", "en cours": "en-cours", "échec": "echec" };
  $("#suite").innerHTML = etat.etapes.map(e => `<li>${e.nom} <span class="${classe[e.etat] || ""}">${e.etat}</span></li>`).join("");
}
$("#publier").onclick = async () => {
  if (!brouillon.essai && !confirm("Publier cet article sur chatourisme.com, dans les quatre langues ?")) return;
  const bouton = $("#publier");
  bouton.disabled = true; $("#en-ligne").hidden = true;
  try {
    await enregistrer();
    await api("/api/publier", { method: "POST" });
    dire($("#etat-publier"), "Publication en cours. Laissez cette page ouverte…");
    for (;;) {
      await new Promise(r => setTimeout(r, 1000));
      const etat = await api("/api/etat");
      afficherSuite(etat);
      if (!etat.fini) continue;
      if (etat.erreur) dire($("#etat-publier"), etat.erreur, true);
      else {
        dire($("#etat-publier"), brouillon.essai ? "Essai terminé : l’article est fabriqué sur cet ordinateur." : "L’article est en ligne.");
        $("#en-ligne").innerHTML = `<a href="${etat.adresse}" target="_blank" rel="noopener">${etat.adresse}</a>`;
        $("#en-ligne").hidden = false;
        const suite = $("#suite").innerHTML;
        afficher(await api("/api/brouillon")); // une page vide pour l'article suivant
        $("#suite").innerHTML = suite;
        $("#apercu").src = "/apercu?" + Date.now();
      }
      break;
    }
  } catch (erreur) { dire($("#etat-publier"), erreur.message, true); }
  bouton.disabled = false;
};

$("#recommencer").onclick = async () => {
  if (!confirm("Effacer ce brouillon et recommencer ? Les photos déposées restent sur l’ordinateur.")) return;
  afficher(await api("/api/nouveau", { method: "POST" }));
  for (const z of ["#etat-rediger", "#etat-publier"]) dire($(z), "");
  $("#en-ligne").hidden = true; $("#apercu").src = "/apercu?" + Date.now();
};

$("#quitter").onclick = async () => {
  try {
    await api("/api/quitter", { method: "POST" });
    document.body.innerHTML = '<p class="arrete">L’outil est arrêté. Vous pouvez fermer cet onglet. Pour le rouvrir, double-cliquez sur son icône.</p>';
  } catch (erreur) { alert(erreur.message); }
};

api("/api/brouillon").then(etat => afficher(etat));

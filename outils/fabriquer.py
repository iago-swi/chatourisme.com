#!/usr/bin/env python3
"""Fabrique les pages des articles à partir des fiches de contenu/articles/.

    python outils/fabriquer.py

Une fiche (un fichier .json) décrit un article : un endroit, une date, des photos, un texte par langue.
Le script écrit, dans site/ et pour chaque langue :
  - la page de chaque article ;
  - la liste de tous les articles ;
  - les derniers articles de l'accueil, entre les deux repères « articles:debut » et « articles:fin » ;
  - l'image de partage de chaque article et le plan du site (sitemap.xml).

Il ne touche à aucune autre page : l'accueil, la carte, « À propos » et les pages écrites à la main
restent du HTML que l'on modifie directement.
"""
import datetime as dt
import html
import json
import re
import time
import unicodedata
from pathlib import Path

from PIL import Image

RACINE = Path(__file__).resolve().parent.parent
SITE = RACINE / "site"
FICHES = RACINE / "contenu" / "articles"
DOMAINE = "https://chatourisme.com"
LANGUES = ["fr", "en", "de", "it"]
VERSION = re.search(r"Chatourisme ([\d.]+)", (SITE / "css" / "style.css").read_text(encoding="utf-8")).group(1)
# Où chercher les images : celles du site, puis (pour l'aperçu d'un brouillon) celles que l'outil de saisie prépare.
IMAGES = [SITE / "images"]
# Les comptes de chatourisme sur les réseaux : les mêmes dans les quatre langues, au pied de chaque page.
RESEAUX = '<a href="https://www.instagram.com/chatourisme/" rel="me noopener">Instagram</a><a href="https://www.facebook.com/chatourisme" rel="me noopener">Facebook</a>'
REPERE = "<!-- Page fabriquée par outils/fabriquer.py à partir de contenu/articles : ne pas la modifier à la main. -->"
PATTE = ('<span class="patte"><span class="ici" lang="{ici}" aria-current="true"><span class="nom">{nom_ici}</span>'
         '<span class="sigle" aria-hidden="true">{sigle_ici}</span></span>{autres} <span class="coussin" aria-hidden="true"></span></span>')
NOMS_LANGUES = {"fr": "Français", "en": "English", "de": "Deutsch", "it": "Italiano"}

PAYS = {
    "tr": {"dossier": {"fr": "turquie", "en": "turkey", "de": "tuerkei", "it": "turchia"},
           "nom": {"fr": "Turquie", "en": "Turkey", "de": "Türkei", "it": "Turchia"}},
    "gr": {"dossier": {"fr": "grece", "en": "greece", "de": "griechenland", "it": "grecia"},
           "nom": {"fr": "Grèce", "en": "Greece", "de": "Griechenland", "it": "Grecia"}},
    "me": {"dossier": {"fr": "montenegro", "en": "montenegro", "de": "montenegro", "it": "montenegro"},
           "nom": {"fr": "Monténégro", "en": "Montenegro", "de": "Montenegro", "it": "Montenegro"}},
}

T = {
    "fr": dict(marque="Chatourisme", locale="fr_FR", liste="articles.html", carte="carte.html", apropos="a-propos.html",
               m_articles="Articles", m_carte="Carte", m_apropos="À propos", aria_menu="Menu principal", aria_langues="Langues", aria_reseaux="Réseaux sociaux",
               h1="Articles", chapo="Un endroit, une date, quelques photos. Les plus récents d’abord.", tous="Tous",
               desc_liste="Tous les articles de chatourisme : un endroit, une date, quelques photos de chats.",
               meme_jour="Le même jour", aussi="Aussi à {ville}", suivant="Article suivant", precedent="Article précédent",
               voisins="Articles voisins", ouvrir_carte="Ouvrir la carte", carte_alt="Carte : {lieu}", pays_aria="Pays",
               derniers="Derniers articles", tous_articles="Tous les articles",
               jours=["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"],
               mois=["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"],
               mois_c=["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]),
    "en": dict(marque="Tourismeow", locale="en_GB", liste="articles.html", carte="map.html", apropos="about.html",
               m_articles="Articles", m_carte="Map", m_apropos="About", aria_menu="Main menu", aria_langues="Languages", aria_reseaux="Social media",
               h1="Articles", chapo="One place, one date, a few photos. Newest first.", tous="All",
               desc_liste="Every Tourismeow article: one place, one date, a few photos of cats.",
               meme_jour="The same day", aussi="Also in {ville}", suivant="Next article", precedent="Previous article",
               voisins="Neighbouring articles", ouvrir_carte="Open the map", carte_alt="Map: {lieu}", pays_aria="Country",
               derniers="Latest articles", tous_articles="All articles",
               jours=["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
               mois=["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
               mois_c=["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]),
    "de": dict(marque="Tourismiau", locale="de_DE", liste="artikel.html", carte="karte.html", apropos="ueber-mich.html",
               m_articles="Artikel", m_carte="Karte", m_apropos="Über mich", aria_menu="Hauptmenü", aria_langues="Sprachen", aria_reseaux="Soziale Netzwerke",
               h1="Artikel", chapo="Ein Ort, ein Datum, ein paar Fotos. Die neuesten zuerst.", tous="Alle",
               desc_liste="Alle Artikel von Tourismiau: ein Ort, ein Datum, ein paar Katzenfotos.",
               meme_jour="Am selben Tag", aussi="Auch in {ville}", suivant="Nächster Artikel", precedent="Vorheriger Artikel",
               voisins="Benachbarte Artikel", ouvrir_carte="Karte öffnen", carte_alt="Karte: {lieu}", pays_aria="Land",
               derniers="Neueste Artikel", tous_articles="Alle Artikel",
               jours=["Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag"],
               mois=["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
               mois_c=["Jan.", "Feb.", "März", "Apr.", "Mai", "Juni", "Juli", "Aug.", "Sept.", "Okt.", "Nov.", "Dez."]),
    "it": dict(marque="Turismiao", locale="it_IT", liste="articoli.html", carte="mappa.html", apropos="chi-sono.html",
               m_articles="Articoli", m_carte="Mappa", m_apropos="Chi sono", aria_menu="Menu principale", aria_langues="Lingue", aria_reseaux="Social network",
               h1="Articoli", chapo="Un luogo, una data, qualche foto. I più recenti per primi.", tous="Tutti",
               desc_liste="Tutti gli articoli di Turismiao: un luogo, una data, qualche foto di gatti.",
               meme_jour="Lo stesso giorno", aussi="Anche a {ville}", suivant="Articolo successivo", precedent="Articolo precedente",
               voisins="Articoli vicini", ouvrir_carte="Apri la mappa", carte_alt="Mappa: {lieu}", pays_aria="Paese",
               derniers="Ultimi articoli", tous_articles="Tutti gli articoli",
               jours=["Lunedì", "Martedì", "Mercoledì", "Giovedì", "Venerdì", "Sabato", "Domenica"],
               mois=["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"],
               mois_c=["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]),
}
INS = "&nbsp;"


def e(texte):
    return html.escape(texte, quote=True)


# ── Dates et heures, dans l'usage de chaque langue ───────────────────────────────────────────
def heure(a, lang):
    """« 7 h 57 », « 7:57 am », « 7.57 Uhr », « 7:57 » ; ou le moment de la journée quand l'heure n'est pas sûre."""
    if not a["heure"]:
        return a[lang]["moment"] or ""
    h, m = map(int, a["heure"].split(":"))
    if lang == "fr":
        return f"{h}{INS}h{INS}{m:02d}"
    if lang == "en":
        return f"{(h - 1) % 12 + 1}:{m:02d}{INS}{'am' if h < 12 else 'pm'}"
    if lang == "de":
        return f"{h}.{m:02d}{INS}Uhr"
    return f"{h}:{m:02d}"


def jour_du_mois(j, lang):
    return f"{j.day}." if lang == "de" else ("1er" if lang == "fr" and j.day == 1 else str(j.day))


def date_longue(a, lang):
    j, t = a["jour"], T[lang]
    virgule = "," if lang == "de" else ""
    texte = f"{t['jours'][j.weekday()]}{virgule} {jour_du_mois(j, lang)} {t['mois'][j.month - 1]} {j.year}"
    return texte + (f", {heure(a, lang)}" if heure(a, lang) else "")


def date_courte(a, lang):
    j = a["jour"]
    texte = f"{jour_du_mois(j, lang).replace('1er', '1')} {T[lang]['mois_c'][j.month - 1]}"
    return texte + (f" · {heure(a, lang)}" if heure(a, lang) else "")


def instant(a):
    return f"{a['date']}T{a['heure']}{a['fuseau']}" if a["heure"] else a["date"]


# ── Les fiches ────────────────────────────────────────────────────────────────────────────────
def ecrire(fichier, texte):
    """Écrit un fichier. Sous Windows, un antivirus ou l'indexation peut le tenir un instant : on réessaie."""
    for essai in range(5):
        try:
            fichier.write_text(texte, encoding="utf-8", newline="\n")
            return
        except OSError:
            if essai == 4:
                raise
            time.sleep(0.4)


def limace(texte):
    """« Débarcadère d’Üsküdar » → « debarcadere-d-uskudar » : le nom de fichier d'une page."""
    texte = unicodedata.normalize("NFKD", texte.replace("ı", "i").replace("İ", "I").replace("ß", "ss").replace("’", " ").replace("'", " "))
    return re.sub(r"[^a-z0-9]+", "-", "".join(c for c in texte if not unicodedata.combining(c)).lower()).strip("-")


def image(nom):
    """Le fichier d'une image, cherché dans les dossiers d'IMAGES ; None s'il n'existe pas."""
    return next((d / nom for d in IMAGES if (d / nom).exists()), None)


def preparer(a, ident, langues=LANGUES):
    """Complète une fiche lue : dates, adresses des pages, taille des photos."""
    a["id"] = ident
    a["jour"] = dt.date.fromisoformat(a["date"])
    a["cle"] = (a["date"], a["tri"])
    for lang in langues:
        a[lang]["url"] = f"{lang}/{PAYS[a['pays']]['dossier'][lang]}/{a[lang]['adresse']}.html"
    for p in a["photos"]:
        p["l"], p["h"] = Image.open(image(p["image"] + ".webp")).size
        p["petite"] = p["image"] + ("-800.webp" if image(p["image"] + "-800.webp") else ".webp")
        p["l800"], p["h800"] = Image.open(image(p["petite"])).size
        p["r"] = round(p["l"] / p["h"], 3)
    return a


def charger():
    articles = [preparer(json.loads(f.read_text(encoding="utf-8")), f.stem) for f in sorted(FICHES.glob("*.json"))]
    return sorted(articles, key=lambda a: a["cle"])  # du plus ancien au plus récent


def lieu_complet(a, lang):
    lieu = a[lang]["lieu"]
    return lieu if lieu == a["ville"] else f"{lieu}, {a['ville']}"


def drapeau(code, racine, alt=""):
    return f'<img class="drapeau" src="{racine}images/drapeaux/{code}.svg" width="21" height="14" alt="{e(alt)}">'


# ── Morceaux communs ──────────────────────────────────────────────────────────────────────────
def entete(lang, vers_langue, autres_langues, pied=False):
    """vers_langue : chemin vers le dossier de la langue ; autres_langues : {langue: chemin de la même page}."""
    t = T[lang]
    liens = "".join(f' <a href="{autres_langues[l]}" lang="{l}" hreflang="{l}"><span class="nom">{NOMS_LANGUES[l]}</span>'
                    f'<span class="sigle" aria-hidden="true">{l.upper()}</span></a>' for l in LANGUES if l != lang)
    reseaux = f'<nav class="reseaux" aria-label="{t["aria_reseaux"]}">{RESEAUX}</nav>' if pied else ""
    patte = PATTE.format(ici=lang, nom_ici=NOMS_LANGUES[lang], sigle_ici=lang.upper(), autres=liens)
    return (f'<div class="entete"><a class="marque" href="{vers_langue}">{t["marque"]}</a>'
            f'<nav class="menu" aria-label="{t["aria_menu"]}"><a href="{vers_langue}{t["liste"]}">{t["m_articles"]}</a>'
            f'<a href="{vers_langue}{t["carte"]}">{t["m_carte"]}</a><a href="{vers_langue}{t["apropos"]}">{t["m_apropos"]}</a></nav>'
            f'{reseaux}<nav class="langues" aria-label="{t["aria_langues"]}" data-ici="{lang.upper()}"{"" if pied else " tabindex=\"0\""}>{patte}</nav></div>')


def tete(lang, titre, description, url, autres_urls, racine, extra=""):
    alternates = "\n".join(f'  <link rel="alternate" hreflang="{l}" href="{DOMAINE}/{autres_urls[l]}">' for l in LANGUES)
    return f'''<!DOCTYPE html>
<html lang="{lang}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(titre)} | {T[lang]["marque"]}</title>
  <meta name="description" content="{e(description)}">
  <link rel="canonical" href="{DOMAINE}/{url}">
{alternates}
  <link rel="alternate" hreflang="x-default" href="{DOMAINE}/{autres_urls["en"]}">
  <meta name="theme-color" content="#FFFFFF">{extra}
  <link rel="icon" href="{racine}images/favicon.svg" type="image/svg+xml">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Alegreya+Sans:wght@400;500;700&family=Yeseva+One&display=swap">'''


def vignette(a, lang, racine, depuis):
    """Une vignette de liste : la première photo, la date, le lieu, le titre."""
    p = a["photos"][0]
    return (f'<a class="vignette" href="{depuis}{a[lang]["url"].split("/", 1)[1]}" style="--r:{p["r"]}">'
            f'<img src="{racine}images/{p["petite"]}" width="{p["l800"]}" height="{p["h800"]}" alt="{e(p[lang]["alt"])}" loading="lazy">'
            f'<span class="v-quand">{date_courte(a, lang)}</span><span class="v-titre">{e(a[lang]["titre"])}</span></a>')


def resume(a, lang, longueur=155):
    texte = html.unescape(re.sub(r"<[^>]+>", "", " ".join(a[lang]["texte"]))).replace("\xa0", " ").replace("\u202f", " ")
    if len(texte) <= longueur:
        return texte
    coupe = texte[:longueur].rsplit(" ", 1)[0].rstrip(",;:")
    return coupe + "…"


def image_de_partage(a, creer=True):
    """1200 × 630, pour les réseaux sociaux : la première photo, recadrée autour de son centre."""
    cible = SITE / "images" / "partage" / f"{a['id']}.jpg"
    if creer and not cible.exists():
        cible.parent.mkdir(parents=True, exist_ok=True)
        photo = Image.open(image(a["photos"][0]["image"] + ".webp")).convert("RGB")
        echelle = max(1200 / photo.width, 630 / photo.height)
        photo = photo.resize((round(photo.width * echelle), round(photo.height * echelle)), Image.LANCZOS)
        gauche, haut = (photo.width - 1200) // 2, round((photo.height - 630) * 0.4)
        photo.crop((gauche, haut, gauche + 1200, haut + 630)).save(cible, "JPEG", quality=82, optimize=True)
    return f"images/partage/{a['id']}.jpg"


# ── La page d'un article ──────────────────────────────────────────────────────────────────────
def page_article(a, articles, lang, apercu=False):
    """apercu : la page d'un brouillon, en une seule langue et sans rien écrire dans site/."""
    t, racine, vers_langue = T[lang], "../../", "../"
    i = articles.index(a)
    avant, apres = (articles[i - 1] if i else None), (articles[i + 1] if i + 1 < len(articles) else None)
    lieu = lieu_complet(a, lang)
    langues = [lang] if apercu else LANGUES
    autres_langues = {l: "../../" + a[l]["url"] if l in langues else "#" for l in LANGUES}

    seule = len(a["photos"]) == 1
    classes = "photos" + (" seule" + (" large" if a["photos"][0]["r"] > 1 else "") if seule else " quatre" if len(a["photos"]) >= 4 else "")
    tailles = "(max-width: 52rem) 92vw, " + ("44rem" if seule and a["photos"][0]["r"] > 1 else "30rem" if seule else "26rem")
    figures = []
    for n, p in enumerate(a["photos"]):
        legende = f'\n          <figcaption>{p[lang]["legende"]}</figcaption>' if p[lang]["legende"] else ""
        figures.append(f'''        <figure style="--r:{p["r"]}">
          <img src="{racine}images/{p["image"]}.webp" srcset="{racine}images/{p["petite"]} {p["l800"]}w, {racine}images/{p["image"]}.webp {p["l"]}w" sizes="{tailles}" width="{p["l"]}" height="{p["h"]}" alt="{e(p[lang]["alt"])}"{"" if n == 0 else ' loading="lazy"'}>{legende}
        </figure>''')

    def voisin(b, classe, libelle):
        if not b:
            return '<span class="vide"></span>'
        return f'<a class="{classe}" href="../{b[lang]["url"].split("/", 1)[1]}"><span>{libelle}</span>{e(b[lang]["titre"])}, {date_courte(b, lang)}</a>'

    meme_jour = [b for b in articles if b is not a and b["date"] == a["date"] and b["ville"] == a["ville"]]
    if meme_jour:
        titre_autres, autres = t["meme_jour"], meme_jour
    else:  # sinon, les articles les plus proches dans le temps au même endroit
        proches = sorted((b for b in articles if b is not a and b["ville"] == a["ville"]), key=lambda b: abs((b["jour"] - a["jour"]).days))[:5]
        titre_autres, autres = t["aussi"].format(ville=a["ville"]), sorted(proches, key=lambda b: b["cle"])
    bloc_autres = ""
    if autres:
        bloc_autres = f'''
    <section class="cadre art-autres">
      <h2>{e(titre_autres)}</h2>
      <div class="mosaique">
        {chr(10).join("        " + vignette(b, lang, racine, "../") for b in autres).strip()}
      </div>
    </section>'''

    partage = image_de_partage(a, creer=not apercu)
    donnees = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": a[lang]["titre"], "datePublished": instant(a),
               "inLanguage": lang, "image": f"{DOMAINE}/{partage}", "author": {"@type": "Person", "name": "Philippe Noth"},
               "contentLocation": {"@type": "Place", "name": f"{lieu}, {PAYS[a['pays']]['nom'][lang]}"}}
    extra = f'''
  <meta property="og:type" content="article">
  <meta property="og:locale" content="{t["locale"]}">
  <meta property="og:site_name" content="{t["marque"]}">
  <meta property="og:title" content="{e(a[lang]["titre"])}">
  <meta property="og:description" content="{e(resume(a, lang))}">
  <meta property="og:url" content="{DOMAINE}/{a[lang]["url"]}">
  <meta property="og:image" content="{DOMAINE}/{partage}">
  <meta property="article:published_time" content="{instant(a)}">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{json.dumps(donnees, ensure_ascii=False)}</script>'''
    return f'''{tete(lang, a[lang]["titre"], resume(a, lang), a[lang]["url"], {l: a[l]["url"] if l in langues else a[lang]["url"] for l in LANGUES}, racine, extra)}
  <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" integrity="sha256-p4NxAoJBhIIN+hmNHrzRCf9tD/miZyoHS5obTRR9BMY=" crossorigin="">
  <link rel="stylesheet" href="{racine}css/style.css?v={VERSION}">
</head>
<body class="article">
{REPERE}
  <header>{entete(lang, vers_langue, autres_langues)}</header>
  <main>
    <article class="cadre art">
      <div class="art-tete">
        <h1>{e(a[lang]["titre"])}</h1>
        <p class="art-ou">{drapeau(a["pays"], racine, PAYS[a["pays"]]["nom"][lang])}{e(lieu)}</p>
        <p class="art-quand"><time datetime="{instant(a)}">{date_longue(a, lang)}</time></p>
      </div>
      <div class="{classes}">
{chr(10).join(figures)}
      </div>
      <div class="art-corps">
        {chr(10).join("        <p>" + p + "</p>" for p in a[lang]["texte"]).strip()}
        <figure class="art-carte">
          <div class="mini-carte" data-lat="{a["lat"]}" data-lon="{a["lon"]}" role="img" aria-label="{e(t["carte_alt"].format(lieu=lieu))}"></div>
          <figcaption>{e(lieu)}. <a href="{vers_langue}{t["carte"]}">{t["ouvrir_carte"]}</a></figcaption>
        </figure>
      </div>
    </article>
    <div class="voisins"><nav class="cadre art-voisins" aria-label="{t["voisins"]}">
      {voisin(avant, "precedent", t["precedent"])}
      {voisin(apres, "suivant", t["suivant"])}
    </nav></div>{bloc_autres}
  </main>
  <footer class="billet-pied">{entete(lang, vers_langue, autres_langues, pied=True)}</footer>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js" integrity="sha256-20nQCchB9co0qIjJZRGuk2/Z9VM+kNiyxNV1lvTlZBo=" crossorigin="" defer></script>
<script src="{racine}js/site.js?v={VERSION}" defer></script>
</body>
</html>
'''


# ── La liste de tous les articles ─────────────────────────────────────────────────────────────
def page_liste(articles, lang):
    t, racine = T[lang], "../"
    recents = articles[::-1]
    groupes = {}
    for a in recents:
        groupes.setdefault((a["jour"].year, a["jour"].month, a["ville"], a["pays"]), []).append(a)
    blocs = []
    for (annee, mois, ville, pays), liste in groupes.items():
        nom_mois = t["mois"][mois - 1]
        blocs.append(f'''    <section class="mois" data-pays="{pays}">
      <h2>{nom_mois[0].upper() + nom_mois[1:]} {annee}<span class="mois-ou">{drapeau(pays, racine)}{e(ville)}, {PAYS[pays]["nom"][lang]}</span></h2>
      <div class="mosaique">
        {chr(10).join("        " + vignette(a, lang, racine, "") for a in liste).strip()}
      </div>
    </section>''')
    presents = [p for p in PAYS if any(a["pays"] == p for a in articles)]
    filtres = f'<button type="button" class="actif" data-pays="" aria-pressed="true">{t["tous"]} <span>{len(articles)}</span></button>' + "".join(
        f'<button type="button" data-pays="{p}" aria-pressed="false">{drapeau(p, racine)}{PAYS[p]["nom"][lang]} <span>{sum(a["pays"] == p for a in articles)}</span></button>'
        for p in presents)
    autres = {l: f"../{l}/{T[l]['liste']}" for l in LANGUES}
    urls = {l: f"{l}/{T[l]['liste']}" for l in LANGUES}
    return f'''{tete(lang, t["h1"], t["desc_liste"], urls[lang], urls, racine)}
  <link rel="stylesheet" href="{racine}css/style.css?v={VERSION}">
</head>
<body class="tous-carnets liste-articles">
{REPERE}
  <header>{entete(lang, "./", autres)}</header>
  <main class="cadre">
    <h1>{t["h1"]}</h1>
    <p class="chapo-liste">{t["chapo"]}</p>
    <p class="filtres-pays" role="group" aria-label="{t["pays_aria"]}">{filtres}</p>
{chr(10).join(blocs)}
  </main>
  <footer class="billet-pied">{entete(lang, "./", autres, pied=True)}</footer>
<script src="{racine}js/site.js?v={VERSION}" defer></script>
</body>
</html>
'''


# ── L'accueil : les cinq derniers articles, entre deux repères ────────────────────────────────
def accueil(articles, lang):
    t, fichier = T[lang], SITE / lang / "index.html"
    page = fichier.read_text(encoding="utf-8")
    derniers = "\n        ".join(vignette(a, lang, "../", "") for a in articles[::-1][:5])
    zone = f'''<!-- articles:debut -->
      <h2>{t["derniers"]}</h2>
      <div class="mosaique">
        {derniers}
      </div>
      <p class="tous"><a class="bouton" href="{t["liste"]}">{t["tous_articles"]}</a></p>
      <!-- articles:fin -->'''
    nouvelle, n = re.subn(r"<!-- articles:debut -->.*?<!-- articles:fin -->", lambda m: zone, page, flags=re.S)
    if n != 1:
        raise SystemExit(f"{fichier.relative_to(RACINE)} : repères « articles:debut » et « articles:fin » introuvables.")
    if nouvelle != page:
        ecrire(fichier, nouvelle)


# ── Le plan du site ───────────────────────────────────────────────────────────────────────────
def plan_du_site():
    pages = sorted(p.relative_to(SITE).as_posix() for p in SITE.rglob("*.html") if p.name != "404.html" and p.parent != SITE)
    lignes = [f"  <url><loc>{DOMAINE}/{p[:-10] if p.endswith('/index.html') else p}</loc></url>" for p in pages]
    ecrire(SITE / "sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                      + "\n".join(lignes) + "\n</urlset>\n")
    return len(pages)


def main():
    articles = charger()
    ecrites = set()
    for a in articles:
        for lang in LANGUES:
            cible = SITE / a[lang]["url"]
            cible.parent.mkdir(parents=True, exist_ok=True)
            ecrire(cible, page_article(a, articles, lang))
            ecrites.add(cible)
    for lang in LANGUES:
        cible = SITE / lang / T[lang]["liste"]
        ecrire(cible, page_liste(articles, lang))
        ecrites.add(cible)
        accueil(articles, lang)
    # Un article retiré ou renommé : sa page fabriquée disparaît. Les pages écrites à la main ne portent pas le repère.
    retirees = 0
    for page in SITE.rglob("*.html"):
        if page not in ecrites and REPERE in page.read_text(encoding="utf-8"):
            page.unlink()
            retirees += 1
    gardees = {f"{a['id']}.jpg" for a in articles}
    for image in (SITE / "images" / "partage").glob("*.jpg"):
        if image.name not in gardees:
            image.unlink()
    n = plan_du_site()
    print(f"{len(articles)} articles, {len(ecrites)} pages fabriquées, {retirees} retirée(s), {n} adresses dans le plan du site.")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""L'outil de saisie : une page, sur cet ordinateur, pour ajouter un article au site.

    Le plus simple : l'icône « Chatourisme, nouvel article » du bureau. Elle ouvre une petite fenêtre de choix
    (outils/lanceur.pyw : publier ou essai, reprendre le brouillon ou repartir de zéro), puis la page.
    python outils/saisie.py            la même chose depuis un terminal : ouvre http://localhost:8142
    python outils/saisie.py --essai    tout fonctionne, sauf l'enregistrement sur GitHub et l'envoi sur le serveur

Si le dépôt n'est pas sur sa branche principale (une version du site est en préparation), l'outil passe de lui-même en essai.

Trois étapes dans la page :
  1. Préparer : des photos, quelques notes, l'endroit (lu dans la photo, à vérifier sur la carte).
  2. Relire   : Claude rédige l'article en français à partir des photos et des notes ; on le corrige dans la page.
  3. Publier  : traduction, fabrication des pages, enregistrement sur GitHub, envoi sur le serveur, contrôle.

Claude n'écrit que les textes. Tout le reste est fait par ce script et par fabriquer.py et mettre-en-ligne.py.
Le serveur n'écoute que cet ordinateur. Les originaux des photos restent dans assets/, qui n'est jamais publié.
"""
import argparse
import datetime as dt
import html
import io
import json
import mimetypes
import os
import re
import shutil
import subprocess
import sys
import threading
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Il manque la bibliothèque d'images Pillow pour ce Python. Installez-la avec :  python -m pip install pillow")

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fabriquer as fab  # noqa: E402

RACINE = fab.RACINE
SITE = fab.SITE
PAGE = RACINE / "outils" / "saisie"
BROUILLONS = RACINE / "contenu" / "brouillons"          # travail en cours, jamais publié
IMAGES_BROUILLON = BROUILLONS / "images"                 # mêmes chemins que site/images, pour l'aperçu
ORIGINAUX = RACINE / "assets" / "input" / "photos" / "articles"
PORT = 8142
MODELE = "sonnet"
ESSAI = False
RAISON_ESSAI = ""
fab.IMAGES.append(IMAGES_BROUILLON)

ETAPES = ["Traduire en anglais, en allemand et en italien", "Mettre les photos en place",
          "Fabriquer les pages et mettre les listes à jour", "Enregistrer sur GitHub",
          "Envoyer sur le serveur, puis contrôler en ligne"]
SANS_FENETRE = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}  # lancé par l'icône, l'outil n'a pas de terminal
serveur = None
publication = {"etapes": [], "fini": True, "erreur": None, "adresse": None}
verrou = threading.Lock()


class Refus(Exception):
    """Une erreur à montrer telle quelle dans la page."""


# ── Le brouillon en cours ─────────────────────────────────────────────────────────────────────
def chemin_brouillon():
    courant = BROUILLONS / "courant.txt"
    if courant.exists() and (BROUILLONS / courant.read_text().strip() / "brouillon.json").exists():
        return BROUILLONS / courant.read_text().strip()
    ident = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    (BROUILLONS / ident).mkdir(parents=True, exist_ok=True)
    courant.write_text(ident)
    ecrire({"id": ident, "compteur": 0, "photos": [], "notes": "", "date": "", "heure": "", "fuseau": "", "lat": None, "lon": None,
            "lieu": "", "ville": "", "pays": "", "titre": "", "texte": ""}, BROUILLONS / ident)
    return BROUILLONS / ident


def lire():
    return json.loads((chemin_brouillon() / "brouillon.json").read_text(encoding="utf-8"))


def ecrire(b, dossier=None):
    (dossier or chemin_brouillon()).joinpath("brouillon.json").write_text(json.dumps(b, ensure_ascii=False, indent=2), encoding="utf-8")
    return b


def nouveau():
    """Abandonne le brouillon en cours. Les originaux déposés restent dans assets/."""
    dossier = chemin_brouillon()
    shutil.rmtree(IMAGES_BROUILLON / "articles" / dossier.name, ignore_errors=True)
    shutil.rmtree(dossier, ignore_errors=True)
    (BROUILLONS / "courant.txt").unlink(missing_ok=True)
    return lire()


# ── Les photos ────────────────────────────────────────────────────────────────────────────────
def degres(valeur, repere):
    d, m, s = (float(x) for x in valeur)
    return round((d + m / 60 + s / 3600) * (1 if repere in "NE" else -1), 5)


def ajouter_photo(nom, octets):
    b = lire()
    try:
        photo = Image.open(io.BytesIO(octets))
        photo.load()
    except Exception:
        raise Refus(f"« {nom} » n'est pas une image lisible. Formats acceptés : JPEG, PNG, WebP.")
    exif = photo.getexif()
    detail, gps = exif.get_ifd(0x8769), exif.get_ifd(0x8825)
    b["compteur"] += 1
    n = b["compteur"]
    entree = {"n": n, "nom": nom, "date": "", "heure": "", "fuseau": "", "lat": None, "lon": None, "alt": "", "legende": ""}
    quand = detail.get(36867) or exif.get(306)
    if quand and re.match(r"\d{4}:\d\d:\d\d \d\d:\d\d", str(quand)):
        entree["date"], entree["heure"] = str(quand)[:10].replace(":", "-"), str(quand)[11:16]
        entree["fuseau"] = str(detail.get(0x9011) or "")
    if gps.get(2) and gps.get(4):
        entree["lat"], entree["lon"] = degres(gps[2], gps.get(1, "N")), degres(gps[4], gps.get(3, "E"))

    # L'original, tel quel, dans assets/ : il garde ses données et ne quitte jamais l'ordinateur.
    dossier = ORIGINAUX / b["id"]
    dossier.mkdir(parents=True, exist_ok=True)
    (dossier / re.sub(r'[\\/:*?"<>|]', "_", nom)).write_bytes(octets)

    # Les copies pour le site : réduites, redressées, sans aucune donnée (ni GPS ni appareil).
    photo = ImageOps.exif_transpose(photo).convert("RGB")
    cible = IMAGES_BROUILLON / "articles" / b["id"]
    cible.mkdir(parents=True, exist_ok=True)
    grande = photo.copy()
    grande.thumbnail((1600, 1600), Image.LANCZOS)
    grande.save(cible / f"{n}.webp", "WEBP", quality=80, method=6)
    if grande.width > 800:
        grande.resize((800, round(grande.height * 800 / grande.width)), Image.LANCZOS).save(cible / f"{n}-800.webp", "WEBP", quality=78, method=6)
    lecture = photo.copy()  # ce que Claude regarde pour rédiger
    lecture.thumbnail((1280, 1280), Image.LANCZOS)
    lecture.save(chemin_brouillon() / f"apercu-{n}.jpg", "JPEG", quality=80)

    b["photos"].append(entree)
    if not b["date"] and entree["date"]:  # la première photo datée donne la date, l'heure et l'endroit
        b["date"], b["heure"], b["fuseau"] = entree["date"], entree["heure"], entree["fuseau"]
    if b["lat"] is None and entree["lat"] is not None:
        b["lat"], b["lon"] = round(entree["lat"], 3), round(entree["lon"], 3)  # au millième de degré : le quartier
    return ecrire(b)


def retirer_photo(n):
    b = lire()
    b["photos"] = [p for p in b["photos"] if p["n"] != n]
    for f in list((IMAGES_BROUILLON / "articles" / b["id"]).glob(f"{n}*.webp")) + [chemin_brouillon() / f"apercu-{n}.jpg"]:
        f.unlink(missing_ok=True)
    return ecrire(b)


def chercher_lieu(lat, lon):
    """Le nom du quartier, de la ville et du pays, demandé à OpenStreetMap pour une position arrondie."""
    url = "https://nominatim.openstreetmap.org/reverse?" + urllib.parse.urlencode(
        {"format": "jsonv2", "lat": round(lat, 3), "lon": round(lon, 3), "zoom": 15, "accept-language": "fr"})
    try:
        r = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "outil-de-saisie-de-site/1.0"}), timeout=10).read())
    except Exception:
        return {}
    ad = r.get("address", {})
    # OpenStreetMap donne parfois les petits lieux dans l'écriture du pays (grec, par exemple) : on prend le premier nom en lettres latines.
    latin = lambda nom: bool(nom) and all(ord(c) < 0x250 or 0x1E00 <= ord(c) < 0x1F00 for c in nom)
    premier = lambda *cles: next((ad[c].removesuffix(" Mahallesi") for c in cles if latin(ad.get(c))), "")
    ville = premier("province", "town", "city_district", "municipality", "city", "county", "state")
    lieu = premier("quarter", "neighbourhood", "suburb", "village", "hamlet", "city_district", "town", "city") or ville
    return {"lieu": lieu, "ville": ville, "pays": ad.get("country_code", "")}


# ── Claude : rédiger, puis traduire ───────────────────────────────────────────────────────────
def claude(consigne, dossier, outils):
    """Un appel à Claude Code sans fenêtre, avec l'abonnement de cet ordinateur. Renvoie l'objet JSON de la réponse."""
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith(("CLAUDE", "ANTHROPIC"))}
    commande = ["claude", "-p", "--output-format", "json", "--model", MODELE, "--tools", outils, "--strict-mcp-config",
                "--disable-slash-commands", "--no-session-persistence"] + (["--allowedTools", outils] if outils else [])
    try:
        r = subprocess.run(commande, input=consigne, capture_output=True, text=True, encoding="utf-8", cwd=dossier, env=env,
                           timeout=300, shell=(os.name == "nt"), **SANS_FENETRE)
        reponse = json.loads(r.stdout)
    except subprocess.TimeoutExpired:
        raise Refus("Claude n'a pas répondu en cinq minutes. Réessayez.")
    except Exception:
        raise Refus("Claude Code n'a pas répondu. Vérifiez qu'il est installé et connecté : ouvrez un terminal et tapez « claude ».")
    if reponse.get("is_error"):
        raise Refus("Claude a refusé la demande : " + str(reponse.get("result"))[:300])
    trouve = re.search(r"\{.*\}", str(reponse.get("result")), re.S)
    try:
        return json.loads(trouve.group(0))
    except Exception:
        raise Refus("La réponse de Claude n'était pas dans le format attendu. Réessayez.")


def typographie(texte):
    """Espaces insécables du français, et rien qui puisse casser la page."""
    texte = html.escape(texte.strip(), quote=False)
    texte = re.sub(r"[ \u00a0\u202f]+([:;?!»])", "\u202f\\1", texte)
    texte = re.sub(r"«[ \u00a0\u202f]*", "«\u202f", texte)
    texte = re.sub(r"(\d{1,2}) ?h ?(\d\d)\b", "\\1\u00a0h\u00a0\\2", texte)
    return texte.replace("'", "’")


def date_en_clair(b):
    j = dt.date.fromisoformat(b["date"])
    h, m = b["heure"].split(":")
    return f"{fab.T['fr']['jours'][j.weekday()].lower()} {j.day} {fab.T['fr']['mois'][j.month - 1]} {j.year}, {int(h)} h {m}"


def rediger():
    b = lire()
    manque = [nom for nom, v in [("une photo", b["photos"]), ("la date", b["date"]), ("l'heure", b["heure"]), ("le lieu", b["lieu"]), ("le pays", b["pays"])] if not v]
    if manque:
        raise Refus("Il manque : " + ", ".join(manque) + ".")
    exemples = "\n".join(f"- « {a['fr']['titre']} » : " + html.unescape(re.sub(r"<[^>]+>", "", " ".join(a["fr"]["texte"])))
                         for a in fab.charger()[-4:])
    photos = "\n".join(f"- apercu-{p['n']}.jpg" + (f" (prise à {p['heure'].replace(':', ' h ')})" if p["heure"] else "") for p in b["photos"])
    consigne = f"""Tu rédiges un petit article en français pour chatourisme.com, un site sur le « chatourisme » : voyager pour aller voir des chats, le plus souvent des chats errants, dans de beaux endroits. L'auteur écrit à la première personne.

Commence par regarder les photos de l'article, qui sont dans le dossier courant, dans cet ordre :
{photos}

Endroit : {b['lieu']}, {b['ville']} ({fab.PAYS[b['pays']]['nom']['fr']})
Date : {date_en_clair(b)}
Notes de l'auteur : {b['notes'] or '(aucune)'}

Règles :
- N'invente aucun fait, aucun souvenir, aucun sentiment. Écris seulement ce que montrent les photos et ce que disent les notes. Si les notes et les photos se contredisent, tiens-t'en aux photos.
- Ne prête pas d'humeur ni d'intention à un chat comme si c'était un fait (« l'air sévère », « il boude ») : décris sa pose. Tu ignores son sexe : écris « un chat », jamais « une chatte », sauf si les notes le disent.
- Un texte court : deux à quatre phrases, en un ou deux paragraphes. Ton sobre, avec une pointe d'humour quand la photo s'y prête. Pas de point d'exclamation, pas d'adjectifs en série.
- Le texte doit se comprendre seul, sans renvoi à un autre article.
- Le titre : six mots au plus, il nomme ce que l'article montre et ne répète pas simplement le nom du lieu.
- Pour chaque photo : une description pour les personnes qui ne voient pas l'image (ce qu'on voit, en une phrase sans point final), et une légende de six mots au plus, ou vide si elle n'apporte rien.

Voici le ton des derniers articles du site :
{exemples}

Réponds uniquement par un objet JSON, sans rien autour :
{{"titre": "…", "texte": ["premier paragraphe", "second paragraphe éventuel"], "photos": [{{"alt": "…", "legende": "…"}}]}}
Le tableau « photos » a une entrée par photo, dans l'ordre donné."""
    r = claude(consigne, chemin_brouillon(), "Read")
    b = lire()
    b["titre"] = str(r.get("titre", "")).strip()
    b["texte"] = "\n\n".join(str(p).strip() for p in r.get("texte", []))
    for p, ecrit in zip(b["photos"], r.get("photos", [])):
        p["alt"], p["legende"] = str(ecrit.get("alt", "")).strip(), str(ecrit.get("legende", "")).strip()
    return ecrire(b)


def traduire(fiche_fr):
    consigne = f"""Traduis cet article de chatourisme.com du français vers l'anglais, l'allemand et l'italien.

{json.dumps(fiche_fr, ensure_ascii=False, indent=1)}

Règles :
- Traduis fidèlement, sans rien ajouter ni retrancher, dans une langue naturelle et avec le même humour discret.
- Les titres s'écrivent comme une phrase : une majuscule au premier mot et aux noms propres seulement (« The blue wall », pas « The Blue Wall »).
- Anglais britannique ; heures au format « 7:57 am ».
- Allemand : tutoiement (du) si le lecteur est interpellé ; n'emploie aucun mot contenant « ß », pour que le texte convienne à la Suisse et à l'Allemagne ; heures au format « 7.57 Uhr ».
- Italien : le lecteur est vouvoyé au pluriel (voi) s'il est interpellé ; heures au format « 7:57 ».
- Garde tels quels les noms propres de lieux (Ortaköy, Üsküdar, Pjaca od drva). Traduis « lieu » seulement si c'est un nom commun ou un lieu qui a un nom usuel dans la langue (Corne d'Or : Golden Horn, Goldenes Horn, Corno d'Oro).
- Le tableau « photos » garde le même nombre d'entrées, dans le même ordre.

Réponds uniquement par un objet JSON, sans rien autour :
{{"en": {{"titre": "…", "lieu": "…", "texte": ["…"], "photos": [{{"alt": "…", "legende": "…"}}]}}, "de": {{…}}, "it": {{…}}}}"""
    r = claude(consigne, chemin_brouillon(), "")
    for l in ("en", "de", "it"):
        if not isinstance(r.get(l), dict) or len(r[l].get("photos", [])) != len(fiche_fr["photos"]) or not r[l].get("titre"):
            raise Refus(f"La traduction ({l}) est incomplète. Réessayez.")
        if l == "de" and "ß" in json.dumps(r[l], ensure_ascii=False):
            r[l] = json.loads(json.dumps(r[l], ensure_ascii=False).replace("ß", "ss"))
    return r


# ── Du brouillon à la fiche d'article ─────────────────────────────────────────────────────────
def fuseau(b):
    """Le décalage horaire : celui de la photo s'il est connu, sinon celui du pays à cette date."""
    if re.fullmatch(r"[+-]\d\d:\d\d", b.get("fuseau") or ""):
        return b["fuseau"]
    j = dt.date.fromisoformat(b["date"])
    dernier = lambda mois: max(dt.date(j.year, mois, d) for d in range(25, 32) if dt.date(j.year, mois, d).weekday() == 6)
    ete = dernier(3) <= j < dernier(10)  # heure d'été européenne
    return {"tr": "+03:00", "gr": "+03:00" if ete else "+02:00"}.get(b["pays"], "+02:00" if ete else "+01:00")


def adresse(lang, pays, lieu, titre, articles):
    base = fab.limace(titre if fab.limace(lieu) in fab.limace(titre) else f"{lieu} {titre}") or "article"
    prises = {a[lang]["adresse"] for a in articles if a["pays"] == pays}
    nom, n = base, 2
    while nom in prises:
        nom, n = f"{base}-{n}", n + 1
    return nom


def fiche(b, articles, traductions=None):
    """La fiche d'article, en français seul (aperçu) ou dans les quatre langues (publication)."""
    paragraphes = [typographie(p) for p in re.split(r"\n\s*\n", b["texte"]) if p.strip()]
    a = {"date": b["date"], "heure": b["heure"], "tri": b["heure"], "fuseau": fuseau(b), "pays": b["pays"], "ville": b["ville"].strip() or b["lieu"].strip(),
         "lat": round(float(b["lat"]), 3), "lon": round(float(b["lon"]), 3),
         "photos": [{"image": f"articles/{b['id']}/{p['n']}", "fr": {"alt": p["alt"].strip().replace("'", "’"), "legende": typographie(p["legende"])}} for p in b["photos"]],
         "fr": {"titre": b["titre"].strip().replace("'", "’"), "lieu": b["lieu"].strip(), "moment": None, "texte": paragraphes}}
    a["fr"]["adresse"] = adresse("fr", a["pays"], a["fr"]["lieu"], a["fr"]["titre"], articles)
    for l, t in (traductions or {}).items():
        propre = lambda texte: html.escape(str(texte).strip(), quote=False).replace("'", "’")
        a[l] = {"titre": str(t["titre"]).strip().replace("'", "’"), "lieu": str(t.get("lieu") or a["fr"]["lieu"]).strip(), "moment": None,
                "texte": [propre(p) for p in t["texte"]]}
        a[l]["adresse"] = adresse(l, a["pays"], a[l]["lieu"], a[l]["titre"], articles)
        for photo, ecrit in zip(a["photos"], t["photos"]):
            photo[l] = {"alt": str(ecrit.get("alt", "")).strip().replace("'", "’"), "legende": propre(ecrit.get("legende", ""))}
    return a


def pret(b):
    return bool(b["photos"] and b["titre"].strip() and b["texte"].strip() and b["date"] and b["heure"] and b["lieu"] and b["pays"] in fab.PAYS and b["lat"] is not None)


def apercu():
    b = lire()
    if not pret(b):
        return ('<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><body style="font:1.1rem/1.5 sans-serif;color:#58627A;padding:2rem">'
                "L’aperçu apparaîtra ici une fois l’article rédigé.</body></html>")
    articles = fab.charger()
    a = fab.preparer(fiche(b, articles), "apercu", langues=["fr"])
    articles = sorted(articles + [a], key=lambda x: x["cle"])
    return fab.page_article(a, articles, "fr", apercu=True).replace("<head>", '<head>\n  <base href="/site/' + a["fr"]["url"] + '">', 1)


# ── Publier ───────────────────────────────────────────────────────────────────────────────────
def git(*args, verifier=True):
    r = subprocess.run(["git", "-C", str(RACINE), *args], capture_output=True, text=True, encoding="utf-8", **SANS_FENETRE)
    if verifier and r.returncode:
        raise Refus(f"git {' '.join(args[:2])} a échoué : {(r.stderr or r.stdout).strip()[:300]}")
    return r.stdout.strip()


def depot_pret():
    if git("branch", "--show-current") != "main":
        raise Refus("Le dépôt n'est pas sur la branche principale (main). Un autre travail est en cours : terminez-le avant de publier un article.")
    if git("status", "--porcelain", "--", "site", "contenu/articles"):
        raise Refus("Le site contient des changements non enregistrés. Terminez-les ou annulez-les avant de publier un article.")
    git("pull", "--quiet")


def publier():
    def etape(i, etat):
        publication["etapes"][i]["etat"] = etat
    try:
        b = lire()
        if not pret(b):
            raise Refus("L'article n'est pas complet : il faut au moins une photo, un titre, un texte, la date, l'heure et l'endroit.")
        if not ESSAI:
            depot_pret()
        articles = fab.charger()
        fr = fiche(b, articles)

        etape(0, "en cours")
        a = fiche(b, articles, traduire({"titre": fr["fr"]["titre"], "lieu": fr["fr"]["lieu"], "texte": [html.unescape(p) for p in fr["fr"]["texte"]],
                                         "photos": [{"alt": p["fr"]["alt"], "legende": html.unescape(p["fr"]["legende"])} for p in fr["photos"]]}))
        ident = f"{a['date']}-{a['heure'].replace(':', '')}-{a['fr']['adresse']}"
        page_fr = f"fr/{fab.PAYS[a['pays']]['dossier']['fr']}/{a['fr']['adresse']}.html"
        etape(0, "fait")

        etape(1, "en cours")
        source, cible = IMAGES_BROUILLON / "articles" / b["id"], SITE / "images" / "articles" / b["id"]
        shutil.copytree(source, cible, dirs_exist_ok=True)
        if any(Image.open(f).getexif() for f in cible.glob("*.webp")):
            raise Refus("Une photo a gardé des données personnelles. Rien n'a été publié.")
        etape(1, "fait")

        etape(2, "en cours")
        (fab.FICHES / f"{ident}.json").write_text(json.dumps(a, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        fab.main()
        etape(2, "fait")

        if ESSAI:
            etape(3, "sauté (essai)")
            etape(4, "sauté (essai)")
            publication["adresse"] = f"http://localhost:{PORT}/site/{page_fr}"
        else:
            etape(3, "en cours")
            branche = f"article/{ident}"
            message = f"Article : {a['fr']['titre']} ({fab.lieu_complet(a, 'fr')}, {a['date']})"
            git("switch", "--quiet", "-c", branche)
            git("add", "--", "site", "contenu/articles")
            git("commit", "--quiet", "-m", message)
            git("push", "--quiet", "-u", "origin", branche)
            corps = f"Nouvel article, dans les quatre langues : {a['fr']['titre']}, {fab.lieu_complet(a, 'fr')}, le {a['date']} à {a['heure']}."
            for commande in (["gh", "pr", "create", "--base", "main", "--head", branche, "--title", message, "--body", corps],
                             ["gh", "pr", "merge", branche, "--merge", "--delete-branch"]):
                r = subprocess.run(commande, cwd=RACINE, capture_output=True, text=True, encoding="utf-8", **SANS_FENETRE)
                if r.returncode:
                    raise Refus(f"GitHub a refusé ({commande[2]}) : {(r.stderr or r.stdout).strip()[:300]}")
            git("switch", "--quiet", "main")
            git("pull", "--quiet")
            etape(3, "fait")

            etape(4, "en cours")
            r = subprocess.run([sys.executable, str(RACINE / "outils" / "mettre-en-ligne.py"), "--envoyer"], capture_output=True, text=True,
                               encoding="utf-8", env={**os.environ, "PYTHONIOENCODING": "utf-8"}, **SANS_FENETRE)
            if r.returncode or "tout est à jour" not in r.stdout:
                raise Refus("L'article est sur GitHub, mais l'envoi sur le serveur a échoué : " + (r.stderr or r.stdout).strip()[-300:])
            etape(4, "fait")
            publication["adresse"] = f"{fab.DOMAINE}/{page_fr}"
        nouveau()  # le brouillon a servi ; les originaux restent dans assets/
    except Refus as erreur:
        publication["erreur"] = str(erreur)
    except Exception as erreur:  # une panne imprévue : on la montre plutôt que de rester muet
        publication["erreur"] = f"Erreur inattendue : {erreur}"
    finally:
        for e in publication["etapes"]:
            if e["etat"] == "en cours":
                e["etat"] = "échec"
        publication["fini"] = True


# ── Le serveur ────────────────────────────────────────────────────────────────────────────────
class Requete(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def repondre(self, corps, type_="application/json; charset=utf-8", code=200):
        if not isinstance(corps, bytes):
            corps = (corps if isinstance(corps, str) else json.dumps(corps, ensure_ascii=False)).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def fichier(self, dossiers, relatif):
        for dossier in dossiers:
            chemin = (dossier / relatif).resolve()
            if chemin.is_file() and dossier.resolve() in chemin.parents:
                return self.repondre(chemin.read_bytes(), mimetypes.guess_type(chemin.name)[0] or "application/octet-stream")
        self.repondre("Introuvable", "text/plain; charset=utf-8", 404)

    def etat(self):
        b = lire()
        return {**b, "pret": pret(b), "en_publication": not publication["fini"], "pays_possibles": {c: p["nom"]["fr"] for c, p in fab.PAYS.items()}, "essai": ESSAI, "raison_essai": RAISON_ESSAI}

    def do_GET(self):
        url = urllib.parse.urlparse(self.path)
        chemin, q = urllib.parse.unquote(url.path), urllib.parse.parse_qs(url.query)
        try:
            if chemin == "/":
                return self.fichier([PAGE], "index.html")
            if chemin == "/api/brouillon":
                return self.repondre(self.etat())
            if chemin == "/api/etat":
                return self.repondre(publication)
            if chemin == "/api/lieu":
                return self.repondre(chercher_lieu(float(q["lat"][0]), float(q["lon"][0])))
            if chemin == "/apercu":
                return self.repondre(apercu(), "text/html; charset=utf-8")
            if chemin.startswith("/brouillon/"):
                return self.fichier([chemin_brouillon()], chemin[11:])
            if chemin.startswith("/site/images/"):
                return self.fichier([SITE / "images", IMAGES_BROUILLON], chemin[13:])
            if chemin.startswith("/site/"):
                relatif = chemin[6:]
                return self.fichier([SITE], relatif + ("index.html" if relatif.endswith("/") or not relatif else ""))
            return self.fichier([PAGE], chemin.lstrip("/"))
        except Refus as erreur:
            self.repondre({"erreur": str(erreur)}, code=400)

    def do_POST(self):
        # Seule la page de l'outil peut donner des ordres : pas un autre site ouvert dans le navigateur.
        origine = self.headers.get("Origin") or ""
        if origine and urllib.parse.urlparse(origine).netloc not in (f"localhost:{PORT}", f"127.0.0.1:{PORT}"):
            return self.repondre({"erreur": "Origine refusée."}, code=403)
        url = urllib.parse.urlparse(self.path)
        q = urllib.parse.parse_qs(url.query)
        corps = self.rfile.read(int(self.headers.get("Content-Length") or 0))
        try:
            with verrou:
                if url.path == "/api/photo":
                    ajouter_photo(q["nom"][0], corps)
                elif url.path == "/api/retirer":
                    retirer_photo(int(q["n"][0]))
                elif url.path == "/api/brouillon":
                    b, recu = lire(), json.loads(corps)
                    for cle in ("notes", "date", "heure", "lat", "lon", "lieu", "ville", "pays", "titre", "texte"):
                        if cle in recu:
                            b[cle] = recu[cle]
                    for p in b["photos"]:
                        for cle in ("alt", "legende"):
                            if f"{cle}-{p['n']}" in recu:
                                p[cle] = recu[f"{cle}-{p['n']}"]
                    ecrire(b)
                elif url.path == "/api/rediger":
                    rediger()
                elif url.path == "/api/nouveau":
                    nouveau()
                elif url.path == "/api/quitter":
                    if not publication["fini"]:
                        raise Refus("Une publication est en cours : attendez qu'elle se termine.")
                    threading.Thread(target=serveur.shutdown, daemon=True).start()
                    return self.repondre({"arrete": True})
                elif url.path == "/api/publier":
                    if not publication["fini"]:
                        raise Refus("Une publication est déjà en cours.")
                    publication.update(etapes=[{"nom": nom, "etat": "en attente"} for nom in ETAPES], fini=False, erreur=None, adresse=None)
                    threading.Thread(target=publier, daemon=True).start()
                else:
                    return self.repondre({"erreur": "Inconnu."}, code=404)
            self.repondre(self.etat())
        except Refus as erreur:
            self.repondre({"erreur": str(erreur)}, code=400)


class Serveur(ThreadingHTTPServer):
    allow_reuse_address = False  # sous Windows, sinon deux exemplaires de l'outil pourraient écouter en même temps


def deja_ouvert():
    try:
        urllib.request.urlopen(f"http://localhost:{PORT}/api/etat", timeout=1.5).read()
        return True
    except Exception:
        return False


def main():
    global ESSAI, RAISON_ESSAI, serveur
    p = argparse.ArgumentParser(description="Outil de saisie des articles.")
    p.add_argument("--essai", action="store_true", help="ne rien enregistrer sur GitHub ni envoyer sur le serveur")
    p.add_argument("--sans-navigateur", action="store_true", help="ne pas ouvrir la page automatiquement")
    p.add_argument("--nouveau", action="store_true", help="abandonner le brouillon en cours et repartir de zéro")
    args = p.parse_args()
    BROUILLONS.mkdir(parents=True, exist_ok=True)
    if sys.stdout is None:  # lancé par l'icône, sans terminal : les messages vont dans un journal
        sys.stdout = sys.stderr = open(BROUILLONS / "journal.txt", "a", encoding="utf-8", buffering=1)
    adresse = f"http://localhost:{PORT}"
    if deja_ouvert():  # l'outil tourne déjà : on rouvre simplement sa page
        if not args.sans_navigateur:
            webbrowser.open(adresse)
        return
    serveur = Serveur(("127.0.0.1", PORT), Requete)
    if args.nouveau:
        nouveau()
    ESSAI = args.essai
    if ESSAI:
        RAISON_ESSAI = "Mode essai : l’article sera fabriqué sur cet ordinateur, mais rien ne partira sur GitHub ni sur le serveur."
    elif git("branch", "--show-current", verifier=False) != "main":
        # Une nouvelle version du site est en préparation : publier maintenant l'enverrait en ligne avec l'article.
        ESSAI = True
        RAISON_ESSAI = "Mode essai : une nouvelle version du site est en préparation, on ne peut donc pas publier pour l’instant. L’article sera fabriqué sur cet ordinateur seulement."
    print(f"Outil de saisie : {adresse}" + ("  (essai : rien ne sera publié)" if ESSAI else ""))
    print("Pour l'arrêter : le bouton « Quitter » de la page, ou Ctrl+C dans cette fenêtre.")
    if not args.sans_navigateur:
        webbrowser.open(adresse)
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

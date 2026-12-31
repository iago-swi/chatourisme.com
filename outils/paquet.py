#!/usr/bin/env python3
"""Le « paquet à coller » : ce qu'il faut pour publier un article sur Facebook et sur Instagram.

    python outils/paquet.py                 le dernier article
    python outils/paquet.py velvet          un article, retrouvé par un bout de son nom
    python outils/paquet.py --tous          tous les articles

Pour chaque article, le script écrit un dossier dans social-media/paquets/ :
  photo-1.jpg, photo-2.jpg…   les photos de l'article, en 1080 × 1350, pour les deux réseaux ;
  story.jpg                   une image verticale, 1080 × 1920, avec le titre et le lieu ;
  legende-instagram.txt       le texte en français puis en anglais, et les mots-dièse ;
  legende-facebook.txt        le même texte, avec l'adresse de l'article.

Il ne publie rien : on colle le paquet à la main dans Meta Business Suite (voir social-media/LISEZ-MOI.md).
Il lit les fiches de contenu/articles/ et les images de site/images/, sans rien y modifier. Un paquet ne se
corrige jamais à la main : on corrige l'article, ou un des deux réglages ci-dessous, et on relance le script.

  social-media/mots-diese.toml    les mots-dièse, par ville et par pays
  social-media/cadrages.toml      où couper une photo quand le recadrage automatique coupe le chat
"""
import argparse
import html
import re
import shutil
import sys
import tomllib
import urllib.request
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fabriquer as fab  # noqa: E402

RESEAUX = fab.RACINE / "social-media"
PAQUETS = RESEAUX / "paquets"
POLICES = RESEAUX / "polices"
MOTS_DIESE = RESEAUX / "mots-diese.toml"
CADRAGES = RESEAUX / "cadrages.toml"

PHOTO = (1080, 1350)            # 4:5, le format vertical qui prend le plus de place à l'écran
STORY = (1080, 1920)
LIMITE = 2200                   # caractères d'une légende sur Instagram
NUIT, PECHE, ROUX, ROUX_FONCE, BLANC, CLAIR = "#1B2440", "#F3C3A6", "#E0883F", "#A9551B", "#FFFFFF", "#C5CCDC"
AVERTISSEMENT = "ARTICLE-PAS-EN-LIGNE.txt"


class TropLong(Exception):
    """La légende dépasse ce qu'Instagram accepte."""


class Introuvable(Exception):
    """Le mot donné ne désigne pas un article, ou en désigne plusieurs."""


# ── Les textes ────────────────────────────────────────────────────────────────────────────────
def texte_brut(texte):
    """Le texte d'une fiche, sans balises ni codes HTML ; les espaces insécables restent des espaces insécables."""
    return html.unescape(re.sub(r"<[^>]+>", "", texte))


def lire_toml(fichier):
    return tomllib.loads(fichier.read_text(encoding="utf-8")) if fichier.exists() else {}


def lieu_et_date(a, lang):
    mois = fab.T[lang]["mois"][a["jour"].month - 1]
    return f"{texte_brut(fab.lieu_complet(a, lang))} · {mois} {a['jour'].year}"


def titre(a, lang):
    """Le titre de l'article, ou rien s'il ne fait que répéter le lieu (« Balat », à Balat)."""
    t = texte_brut(a[lang]["titre"])
    return "" if t.casefold() in {texte_brut(a[lang]["lieu"]).casefold(), a["ville"].casefold()} else t


def entete(a, lang):
    """« Velvet Cafe · Balat, Istanbul · décembre 2025 » : la première ligne d'une légende."""
    return " · ".join(filter(None, [titre(a, lang), lieu_et_date(a, lang)]))


def mots_diese(a, reglages):
    """Cinq au plus : ceux de toujours, puis ceux de la ville, puis ceux du pays."""
    mots = [*reglages.get("toujours", ["#chatourisme", "#tourismeow"]),
            *reglages.get("villes", {}).get(a["ville"], []), *reglages.get("pays", {}).get(a["pays"], [])]
    return list(dict.fromkeys(mots))[:5]


def legende(a, reseau, reglages):
    """Le texte à coller : français, tiret, anglais, lien, mots-dièse. reseau : « instagram » ou « facebook »."""
    if reseau == "facebook":
        lien = f"L’article\u00a0: {fab.DOMAINE}/{a['fr']['url']}\nIn English: {fab.DOMAINE}/{a['en']['url']}"
    else:
        lien = "chatourisme.com · lien dans la bio / link in bio"
    blocs = []
    for lang in ("fr", "en"):
        blocs += [entete(a, lang), *(texte_brut(p) for p in a[lang]["texte"])]
        blocs.append("—" if lang == "fr" else lien)
    texte = "\n\n".join([*blocs, " ".join(mots_diese(a, reglages))]) + "\n"
    if len(texte) > LIMITE:
        raise TropLong(f"{a['id']} : la légende fait {len(texte)} caractères, Instagram en accepte {LIMITE}. "
                       "Le remède est de raccourcir l'article.")
    return texte


# ── Les images ────────────────────────────────────────────────────────────────────────────────
def recadrer(photo, centre=0.5, format=PHOTO):
    """La photo au format voulu. centre, de 0 à 1 : où placer la fenêtre le long du côté que l'on coupe
    (0 : tout à gauche ou tout en haut ; 0,5 : au milieu ; 1 : tout à droite ou tout en bas)."""
    largeur, hauteur = format
    echelle = max(largeur / photo.width, hauteur / photo.height)
    photo = photo.convert("RGB").resize((max(largeur, round(photo.width * echelle)), max(hauteur, round(photo.height * echelle))), Image.LANCZOS)
    gauche, haut = round((photo.width - largeur) * centre), round((photo.height - hauteur) * centre)
    return photo.crop((gauche, haut, gauche + largeur, haut + hauteur))


def enregistrer(image, fichier):
    """Un JPEG sans aucune donnée de prise de vue : on recopie les points de l'image, rien d'autre."""
    propre = Image.new("RGB", image.size)
    propre.paste(image)
    propre.save(fichier, "JPEG", quality=90, optimize=True)


def police(nom, taille):
    """Une police du site, rangée dans social-media/polices/ : « YesevaOne-Regular », « AlegreyaSans-Medium »…"""
    return ImageFont.truetype(str(POLICES / f"{nom}.ttf"), taille)


def _courbe(p0, p1, p2, p3, pas=24):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t ** 2 * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (i / pas for i in range(pas + 1))]


def tete_de_chat(taille):
    """La tête de chat rousse du site (site/images/favicon.svg), sur fond transparent, dans un carré de « taille » points."""
    k = taille * 4 / 64                                                   # dessinée quatre fois trop grande, puis réduite
    image = Image.new("RGBA", (taille * 4, taille * 4), (0, 0, 0, 0))
    dessin = ImageDraw.Draw(image)
    tete = [((12, 36), (9, 24), (10, 13), (12, 8)), ((12, 8), (20, 11), (25, 15), (28, 19)),
            ((28, 19), (28, 19), (36, 19), (36, 19)), ((36, 19), (39, 15), (44, 11), (52, 8)),
            ((52, 8), (54, 13), (55, 24), (52, 36)), ((52, 36), (52, 48), (43, 55), (32, 55)),
            ((32, 55), (21, 55), (12, 48), (12, 36))]
    dessin.polygon([(x * k, y * k) for c in tete for x, y in _courbe(*c)], fill=ROUX)

    def trait(points, couleur, epaisseur):
        points = [(x * k, y * k) for x, y in points]
        dessin.line(points, fill=couleur, width=round(epaisseur * k), joint="curve")
        for x, y in (points[0], points[-1]):                              # des bouts ronds
            r = epaisseur * k / 2
            dessin.ellipse((x - r, y - r, x + r, y + r), fill=couleur)

    for x, y0, y1 in ((32, 22, 31), (25, 23, 29), (39, 23, 29)):         # les rayures du front
        trait([(x, y0), (x, y1)], ROUX_FONCE, 3.5)
    for x in (19, 37):                                                    # les yeux fermés
        trait(_courbe((x, 39), (x + 2, 42), (x + 6, 42), (x + 8, 39)), NUIT, 3)
    return image.resize((taille, taille), Image.LANCZOS)


def lignes(texte, fonte, largeur):
    """Le texte coupé en lignes qui tiennent dans la largeur donnée."""
    sorties, ligne = [], ""
    for mot in texte.split(" "):
        essai = f"{ligne} {mot}".strip()
        if ligne and fonte.getlength(essai) > largeur:
            sorties.append(ligne)
            ligne = mot
        else:
            ligne = essai
    return sorties + [ligne]


def story(a, centre=0.5):
    """L'image verticale : la première photo, le titre dans les deux langues, le lieu, les deux mots et l'adresse du site.
    Rien d'important dans les 250 points du haut ni dans les 250 du bas, qu'Instagram recouvre de ses boutons."""
    image = Image.new("RGB", STORY, NUIT)
    dessin = ImageDraw.Draw(image)
    marge, largeur = 120, 840
    photo = recadrer(Image.open(fab.image(a["photos"][0]["image"] + ".webp")), centre, (largeur, 1050))
    masque = Image.new("L", photo.size, 0)
    ImageDraw.Draw(masque).rounded_rectangle((0, 0, *photo.size), 28, fill=255)
    image.paste(photo, (marge, 240), masque)

    y = 1332
    grand, moyen, petit = police("YesevaOne-Regular", 72), police("AlegreyaSans-Medium", 44), police("AlegreyaSans-Regular", 38)
    fr, en = titre(a, "fr") or texte_brut(fab.lieu_complet(a, "fr")), titre(a, "en") or texte_brut(fab.lieu_complet(a, "en"))
    for ligne in lignes(fr, grand, largeur)[:2]:
        dessin.text((marge, y), ligne, font=grand, fill=BLANC)
        y += 84
    y += 10
    if en != fr:
        dessin.text((marge, y), lignes(en, moyen, largeur)[0], font=moyen, fill=PECHE)
        y += 58
    dessin.text((marge, y), lieu_et_date(a, "fr"), font=petit, fill=CLAIR)

    bas = 1650                                                            # la signature : toujours au même endroit
    dessin.line((marge, bas - 24, marge + largeur, bas - 24), fill="#3A4566", width=2)
    tete = tete_de_chat(68)
    image.paste(tete, (marge - 8, bas - 10), tete)
    gras = police("AlegreyaSans-Bold", 36)
    dessin.text((marge + 70, bas + 2), "Chatourisme · Tourismeow", font=gras, fill=BLANC)
    adresse = "chatourisme.com"
    dessin.text((marge + largeur - gras.getlength(adresse), bas + 2), adresse, font=gras, fill=PECHE)
    return image


# ── Le paquet ─────────────────────────────────────────────────────────────────────────────────
def en_ligne(a):
    """Vrai si les pages française et anglaise de l'article répondent sur le site. Faux au moindre doute."""
    try:
        for lang in ("fr", "en"):
            demande = urllib.request.Request(f"{fab.DOMAINE}/{a[lang]['url']}", method="HEAD", headers={"User-Agent": "paquet"})
            with urllib.request.urlopen(demande, timeout=8) as reponse:
                if reponse.status != 200:
                    return False
        return True
    except Exception:
        return False


def trouver(articles, mot):
    """L'article que désigne un bout de nom (« velvet », « Velvet Cafe ») ; sans mot, le plus récent."""
    if not mot:
        return articles[-1]
    trouves = [a for a in articles if fab.limace(mot) in a["id"]]
    if len(trouves) == 1:
        return trouves[0]
    choix = trouves or articles
    liste = "\n".join(f"  {a['id']}" for a in choix[-12:])
    raise Introuvable((f"« {mot} » désigne {len(trouves)} articles. Soyez plus précis :\n" if trouves
                       else f"Aucun article ne contient « {mot} ». Les derniers :\n") + liste)


def fabriquer_paquet(a, reglages, cadrages, controle=en_ligne, sortie=PAQUETS):
    """Écrit le dossier du paquet (il est vidé d'abord) et rend son chemin."""
    textes = {reseau: legende(a, reseau, reglages) for reseau in ("instagram", "facebook")}   # avant d'écrire : peut refuser
    dossier = Path(sortie) / a["id"]
    if dossier.exists():
        shutil.rmtree(dossier)
    dossier.mkdir(parents=True)
    for n, p in enumerate(a["photos"][:10], 1):
        enregistrer(recadrer(Image.open(fab.image(p["image"] + ".webp")), cadrages.get(p["image"], 0.5)), dossier / f"photo-{n}.jpg")
    enregistrer(story(a, cadrages.get(a["photos"][0]["image"], 0.5)), dossier / "story.jpg")
    for reseau, texte in textes.items():
        (dossier / f"legende-{reseau}.txt").write_text(texte, encoding="utf-8", newline="\n")
    if not controle(a):
        (dossier / AVERTISSEMENT).write_text(
            "Cet article n'était pas en ligne sur chatourisme.com quand ce paquet a été fabriqué.\n"
            "Ne publiez pas ce paquet : le lien de la légende ne mènerait nulle part.\n"
            "Une fois l'article en ligne, relancez « python outils/paquet.py » : ce fichier disparaîtra.\n", encoding="utf-8")
    return dossier


def main(argv=None):
    sys.stdout.reconfigure(errors="replace")                              # une console qui ne connaît pas « İ » écrit « ? »
    lecteur = argparse.ArgumentParser(description="Fabrique le paquet à coller d'un article pour Facebook et Instagram.")
    lecteur.add_argument("mot", nargs="?", help="un bout du nom de l'article ; sans rien, le dernier article")
    lecteur.add_argument("--tous", action="store_true", help="tous les articles")
    lecteur.add_argument("--sortie", default=PAQUETS, help="un autre dossier que social-media/paquets (pour les essais)")
    lecteur.add_argument("--sans-controle", action="store_true", help="ne pas demander au site si l'article est en ligne")
    choix = lecteur.parse_args(argv)
    articles = fab.charger()
    reglages, cadrages = lire_toml(MOTS_DIESE), lire_toml(CADRAGES)
    try:
        cibles = articles if choix.tous else [trouver(articles, choix.mot)]
    except Introuvable as erreur:
        print(erreur)
        return 1
    rates = 0
    for a in cibles:
        try:
            dossier = fabriquer_paquet(a, reglages, cadrages, (lambda a: False) if choix.sans_controle else en_ligne, choix.sortie)
        except TropLong as erreur:
            rates += 1
            print(f"REFUSÉ   {erreur}")
            continue
        etat = "PAS EN LIGNE, ne pas publier" if (dossier / AVERTISSEMENT).exists() else "prêt à coller"
        print(f"{etat:30} {dossier}")
    return 1 if rates else 0


if __name__ == "__main__":
    sys.exit(main())

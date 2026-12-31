#!/usr/bin/env python3
"""Les images des deux comptes, Facebook et Instagram : photo de profil, couverture, post de présentation.

    python outils/visuels_comptes.py

À relancer seulement si l'affiche du site ou la tête de chat changent. Le script écrit dans
social-media/facebook/images/ et social-media/instagram/images/, et nulle part ailleurs.

Ce sont des illustrations, les mêmes que sur le site : l'affiche (site/images/affiche/) et la tête de chat
(site/images/favicon.svg). Aucune photo d'article n'est utilisée : ces images ne dépendent pas des articles.
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paquet  # noqa: E402

AFFICHE = paquet.fab.SITE / "images" / "affiche"
FACEBOOK = paquet.RESEAUX / "facebook" / "images"
INSTAGRAM = paquet.RESEAUX / "instagram" / "images"


def profil():
    """1080 × 1080. Les réseaux la montrent dans un rond : la tête de chat reste loin des bords."""
    image = Image.new("RGB", (1080, 1080), paquet.NUIT)
    tete = paquet.tete_de_chat(760)
    image.paste(tete, (160, 160), tete)
    return image


def couverture():
    """1640 × 624. Sur téléphone, Facebook ne montre que le milieu (de 305 à 1390 points) : la mosquée et le chat y tiennent.
    Pour cela il faut une scène un peu plus large que l'affiche : ses deux bords sont prolongés par leur reflet,
    ce qui ne se voit que sur grand écran, tout au bord."""
    affiche = Image.open(AFFICHE / "jour-2400.webp").convert("RGB")
    gauche, droite = 110, 150                                             # points ajoutés de chaque côté
    large = Image.new("RGB", (affiche.width + gauche + droite, affiche.height))
    large.paste(affiche, (gauche, 0))
    large.paste(ImageOps.mirror(affiche.crop((0, 0, gauche, affiche.height))), (0, 0))
    large.paste(ImageOps.mirror(affiche.crop((affiche.width - droite, 0, affiche.width, affiche.height))), (gauche + affiche.width, 0))
    hauteur = round(large.width * 624 / 1640)
    return large.crop((0, affiche.height - hauteur, large.width, affiche.height)).resize((1640, 624), Image.LANCZOS)


def presentation():
    """1080 × 1350 : l'affiche en hauteur, avec les deux mots dans le ciel."""
    image = Image.open(AFFICHE / "jour-mobile.webp").convert("RGB").crop((0, 520, 1080, 1870))
    dessin = ImageDraw.Draw(image)
    grand, petit = paquet.police("YesevaOne-Regular", 124), paquet.police("AlegreyaSans-Medium", 42)
    y = 120
    for mot, phrase in (("Chatourisme", "choisir sa destination pour ses chats"),
                        ("Tourismeow", "choosing where to go for the cats")):
        dessin.text((90, y), mot, font=grand, fill=paquet.NUIT)
        dessin.text((96, y + 150), phrase, font=petit, fill=paquet.NUIT)
        y += 250
    return image


def main():
    for dossier in (FACEBOOK, INSTAGRAM):
        dossier.mkdir(parents=True, exist_ok=True)
        profil().save(dossier / "profil.png")
        paquet.enregistrer(presentation(), dossier / "post-presentation.jpg")
    paquet.enregistrer(couverture(), FACEBOOK / "couverture.jpg")
    for f in sorted([*FACEBOOK.iterdir(), *INSTAGRAM.iterdir()]):
        print(f"{Image.open(f).size}  {f.relative_to(paquet.RESEAUX)}")


if __name__ == "__main__":
    main()

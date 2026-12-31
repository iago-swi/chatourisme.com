#!/usr/bin/env python3
"""Les contrôles de outils/paquet.py.

    python outils/test_paquet.py

Chaque fonction « test_… » vérifie une promesse du paquet à coller. Les contrôles lisent les vraies fiches
de contenu/articles/ et écrivent dans un dossier provisoire : ils ne touchent à rien dans le projet.
"""
import copy
import os
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paquet  # noqa: E402

ARTICLES = paquet.fab.charger()
REGLAGES = paquet.lire_toml(paquet.MOTS_DIESE)


def article(bout):
    return next(a for a in ARTICLES if bout in a["id"])


def test_texte_brut():
    assert paquet.texte_brut("14&nbsp;h <em>x</em>") == "14\u00a0h x"
    assert paquet.texte_brut("L’heure &amp; le lieu") == "L’heure & le lieu"


def test_recadrer():
    assert paquet.recadrer(Image.new("RGB", (1205, 1600))).size == (1080, 1350)
    assert paquet.recadrer(Image.new("RGB", (1600, 1205))).size == (1080, 1350)
    large = Image.new("RGB", (1600, 1200), (255, 0, 0))
    large.paste((0, 0, 255), (800, 0, 1600, 1200))                     # rouge à gauche, bleu à droite
    assert paquet.recadrer(large, 0).getpixel((540, 675))[0] > 200      # tout à gauche : le rouge
    assert paquet.recadrer(large, 1).getpixel((540, 675))[2] > 200      # tout à droite : le bleu


def test_entete():
    a = article("balat-velvet-cafe")
    assert paquet.entete(a, "fr") == "Velvet Cafe · Balat, Istanbul · décembre 2025"
    assert paquet.entete(a, "en") == "Velvet Cafe · Balat, Istanbul · December 2025"


def test_entete_sans_doublon():
    assert paquet.entete(article("2024-04-08-1122-balat"), "fr") == "Balat, Istanbul · avril 2024"


def test_mots_diese():
    for a in ARTICLES:
        mots = paquet.mots_diese(a, REGLAGES)
        assert mots[:2] == ["#chatourisme", "#tourismeow"], a["id"]
        assert len(mots) <= 5 and len(set(mots)) == len(mots), a["id"]
        assert all(m.startswith("#") and " " not in m for m in mots), a["id"]


def test_legende():
    for a in ARTICLES:
        for reseau in ("instagram", "facebook"):
            texte = paquet.legende(a, reseau, REGLAGES)
            assert len(texte) <= 2200, a["id"]
            assert "\n—\n" in texte, a["id"]
            fr, en = paquet.texte_brut(a["fr"]["texte"][0]), paquet.texte_brut(a["en"]["texte"][0])
            assert 0 < texte.index(fr) < texte.index("\n—\n") < texte.index(en), a["id"]
            assert "&nbsp;" not in texte and "<" not in texte, a["id"]
            assert texte.rstrip().splitlines()[-1].startswith("#chatourisme #tourismeow"), a["id"]
        insta, face = paquet.legende(a, "instagram", REGLAGES), paquet.legende(a, "facebook", REGLAGES)
        assert "http" not in insta and "lien dans la bio / link in bio" in insta, a["id"]
        assert f"https://chatourisme.com/{a['fr']['url']}" in face, a["id"]
        assert f"https://chatourisme.com/{a['en']['url']}" in face, a["id"]


def test_trop_long():
    a = copy.deepcopy(article("balat-velvet-cafe"))
    a["fr"]["texte"] = ["mot " * 750]
    try:
        paquet.legende(a, "instagram", REGLAGES)
    except paquet.TropLong:
        return
    raise AssertionError("une légende de plus de 2200 caractères doit être refusée")


def test_trouver():
    assert paquet.trouver(ARTICLES, "velvet")["id"] == "2025-12-19-1400-balat-velvet-cafe"
    assert paquet.trouver(ARTICLES, "Velvet Cafe")["id"] == "2025-12-19-1400-balat-velvet-cafe"
    assert paquet.trouver(ARTICLES, None)["id"] == ARTICLES[-1]["id"]
    for mot in ("kotor", "zzz"):
        try:
            paquet.trouver(ARTICLES, mot)
        except paquet.Introuvable:
            continue
        raise AssertionError(f"« {mot} » ne désigne pas un seul article : il faut le dire")


def test_paquet():
    a = article("kotor-l-heure-bleue")                                   # verticale, horizontale, verticale
    with tempfile.TemporaryDirectory() as tmp:
        dossier = paquet.fabriquer_paquet(a, REGLAGES, {}, controle=lambda a: True, sortie=Path(tmp))
        attendus = {f"photo-{n}.jpg" for n in range(1, len(a["photos"]) + 1)}
        attendus |= {"story.jpg", "legende-instagram.txt", "legende-facebook.txt"}
        assert {f.name for f in dossier.iterdir()} == attendus
        for f in dossier.glob("*.jpg"):
            with Image.open(f) as im:
                assert im.format == "JPEG" and im.mode == "RGB", f.name
                assert im.size == ((1080, 1920) if f.name == "story.jpg" else (1080, 1350)), f.name
                assert not im.getexif() and "exif" not in im.info, f.name
        assert (dossier / "legende-facebook.txt").read_text(encoding="utf-8") == paquet.legende(a, "facebook", REGLAGES)


def test_pas_en_ligne():
    a = article("kotor-pjaca-od-drva")
    with tempfile.TemporaryDirectory() as tmp:
        dossier = paquet.fabriquer_paquet(a, REGLAGES, {}, controle=lambda a: False, sortie=Path(tmp))
        assert (dossier / "ARTICLE-PAS-EN-LIGNE.txt").exists()
        dossier = paquet.fabriquer_paquet(a, REGLAGES, {}, controle=lambda a: True, sortie=Path(tmp))
        assert not (dossier / "ARTICLE-PAS-EN-LIGNE.txt").exists()          # refait : l'avertissement disparaît


def test_sortie_console():
    """Une console Windows en cp1252 ne sait pas écrire « İ » : le programme ne doit pas s'arrêter pour ça."""
    with tempfile.TemporaryDirectory() as tmp:
        commande = [sys.executable, str(Path(__file__).with_name("paquet.py")), "inciburnu", "--sortie", tmp, "--sans-controle"]
        fini = subprocess.run(commande, env=dict(os.environ, PYTHONIOENCODING="cp1252"), capture_output=True)
        assert fini.returncode == 0, fini.stderr.decode("cp1252", "replace")
        assert (Path(tmp) / "2024-04-08-1733-kadikoy-inciburnu" / "story.jpg").exists()


if __name__ == "__main__":
    sys.stdout.reconfigure(errors="replace")
    rates = 0
    for nom, fonction in list(globals().items()):
        if nom.startswith("test_"):
            try:
                fonction()
                print("ok    ", nom)
            except Exception:
                rates += 1
                print("RATÉ  ", nom)
                traceback.print_exc()
    print(f"\n{rates} contrôle(s) raté(s)" if rates else "\nTous les contrôles passent.")
    sys.exit(1 if rates else 0)

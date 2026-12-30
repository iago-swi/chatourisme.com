#!/usr/bin/env python3
"""Mise en ligne de site/ chez Infomaniak, depuis cet ordinateur.

    python outils/mettre-en-ligne.py                 essai à blanc : liste les différences, n'envoie rien
    python outils/mettre-en-ligne.py --envoyer       envoie les fichiers nouveaux ou modifiés
    python outils/mettre-en-ligne.py --envoyer --supprimer
                                                     retire aussi du serveur ce qui n'est plus dans site/
    python outils/mettre-en-ligne.py --methode ftp   même chose par FTP (secours), avec le mot de passe

Ce qui part en ligne est le dossier site/ tel qu'il est enregistré dans git (dernier commit),
pas les fichiers en cours de modification. Le script ne touche qu'au dossier du site sur le serveur.

Les accès sont dans outils/acces.local.toml, qui reste sur cet ordinateur (voir acces.exemple.toml).
"""
import argparse
import getpass
import hashlib
import io
import posixpath
import re
import subprocess
import sys
import tarfile
import tempfile
import tomllib
import urllib.request
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
ACCES = RACINE / "outils" / "acces.local.toml"
TEXTE = (".html", ".css", ".js", ".svg", ".xml", ".txt", ".json", ".htaccess")
# Fichiers que l'hébergeur pose lui-même dans le dossier du site : on ne les signale pas et on ne les supprime jamais.
PROTEGES = (".user.ini", ".well-known/")


def empreinte(octets):
    return hashlib.sha256(octets).hexdigest()


def lire_acces():
    if not ACCES.exists():
        sys.exit(f"Il manque {ACCES.relative_to(RACINE)} : copier outils/acces.exemple.toml et le remplir.")
    acces = tomllib.loads(ACCES.read_text(encoding="utf-8"))
    # Garde-fou : l'hébergement contient d'autres sites. On ne sort jamais de sites/<un seul dossier>.
    if not re.fullmatch(r"sites/[A-Za-z0-9][A-Za-z0-9.-]*", acces["dossier"]):
        sys.exit(f"Dossier refusé : « {acces['dossier']} ». Il doit avoir la forme sites/nom-du-site.")
    return acces


def site_enregistre():
    """Le contenu de site/ au dernier commit : {chemin: octets}, avec les fins de ligne du dépôt."""
    modifs = subprocess.run(["git", "-C", str(RACINE), "status", "--porcelain", "--", "site"],
                            capture_output=True, text=True, check=True).stdout.strip()
    archive = subprocess.run(["git", "-C", str(RACINE), "-c", "core.autocrlf=false", "archive", "--format=tar", "HEAD", "site"],
                             capture_output=True, check=True).stdout
    fichiers = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        for membre in tar:
            if membre.isfile():
                fichiers[membre.name.removeprefix("site/")] = tar.extractfile(membre).read()
    return fichiers, modifs


# ── Par SSH, avec la clé réservée à la mise en ligne ──────────────────────────────────────────
class ParSSH:
    nom = "SSH"

    def __init__(self, acces):
        self.dossier = acces["dossier"]
        cle = str(Path(acces["cle"]).expanduser())
        self.options = ["-i", cle, "-o", "IdentitiesOnly=yes", "-o", "BatchMode=yes",
                        "-o", "StrictHostKeyChecking=yes", "-o", "ConnectTimeout=20"]
        self.cible = f"{acces['compte']}@{acces['serveur']}"

    def lister(self):
        """{chemin: empreinte} de tous les fichiers du dossier du site, calculée sur le serveur."""
        commande = f"cd '{self.dossier}' && find . -type f -print0 | xargs -0 -r sha256sum"
        r = subprocess.run(["ssh", *self.options, self.cible, commande], capture_output=True)
        if r.returncode:
            sys.exit("Connexion SSH impossible :\n" + r.stderr.decode(errors="replace").strip())
        distant = {}
        for ligne in r.stdout.decode("utf-8", errors="replace").splitlines():
            somme, _, chemin = ligne.partition("  ")
            distant[chemin.removeprefix("./")] = somme
        return distant

    def pareil(self, distant, chemin, octets):
        return distant.get(chemin) == empreinte(octets)

    def appliquer(self, envoyer, supprimer):
        with tempfile.TemporaryDirectory() as tmp:
            ordres, faits = [], set()
            for chemin, octets in envoyer.items():
                local = Path(tmp, chemin)
                local.parent.mkdir(parents=True, exist_ok=True)
                local.write_bytes(octets)
                parties = posixpath.dirname(chemin).split("/") if "/" in chemin else []
                for i in range(1, len(parties) + 1):  # crée les dossiers manquants ; « - » : on continue s'ils existent
                    d = "/".join(parties[:i])
                    if d not in faits:
                        faits.add(d)
                        ordres.append(f'-mkdir "{self.dossier}/{d}"')
                ordres.append(f'put "{chemin}" "{self.dossier}/{chemin}"')
            ordres += [f'rm "{self.dossier}/{chemin}"' for chemin in supprimer]
            Path(tmp, "ordres.txt").write_text("\n".join(ordres) + "\n", encoding="utf-8")
            r = subprocess.run(["sftp", *self.options, "-b", "ordres.txt", self.cible], cwd=tmp, capture_output=True, text=True)
            if r.returncode:
                sys.exit("L'envoi par SFTP a échoué :\n" + r.stderr.strip())


# ── Par FTP, en secours, avec le mot de passe du compte ───────────────────────────────────────
class ParFTP:
    nom = "FTP"

    def __init__(self, acces):
        from ftplib import FTP_TLS
        self.dossier = acces["dossier"]
        self.ftp = FTP_TLS(acces["serveur"], timeout=40)
        self.ftp.login(acces["compte"], getpass.getpass(f"Mot de passe FTP de {acces['compte']} : "))
        self.ftp.prot_p()  # les fichiers aussi voyagent chiffrés

    def lister(self):
        """{chemin: taille}. Le FTP ne sait pas calculer d'empreinte : voir pareil()."""
        distant = {}

        def parcourir(sous):
            for nom, faits in self.ftp.mlsd(posixpath.join(self.dossier, sous)):
                chemin = posixpath.join(sous, nom)
                if faits.get("type") == "dir":
                    parcourir(chemin)
                elif faits.get("type") == "file":
                    distant[chemin] = int(faits.get("size", -1))
        parcourir("")
        return distant

    def pareil(self, distant, chemin, octets):
        if distant.get(chemin) != len(octets):
            return False
        if not chemin.lower().endswith(TEXTE):
            return True  # une image de même taille au même endroit est tenue pour identique
        tampon = io.BytesIO()  # un texte de même taille peut avoir changé : on le relit
        self.ftp.retrbinary(f"RETR {self.dossier}/{chemin}", tampon.write)
        return tampon.getvalue() == octets

    def appliquer(self, envoyer, supprimer):
        faits = set()
        for chemin, octets in envoyer.items():
            parties = posixpath.dirname(chemin).split("/") if "/" in chemin else []
            for i in range(1, len(parties) + 1):
                d = "/".join(parties[:i])
                if d not in faits:
                    faits.add(d)
                    try:
                        self.ftp.mkd(f"{self.dossier}/{d}")
                    except Exception:
                        pass  # le dossier existe déjà
            self.ftp.storbinary(f"STOR {self.dossier}/{chemin}", io.BytesIO(octets))
        for chemin in supprimer:
            self.ftp.delete(f"{self.dossier}/{chemin}")


def accueil_en_ligne(acces, fichiers):
    """La page servie à la racine du domaine est-elle bien notre index.html ?"""
    try:
        requete = urllib.request.Request(acces["adresse"].rstrip("/") + "/", headers={"User-Agent": "mise-en-ligne"})
        en_ligne = urllib.request.urlopen(requete, timeout=20).read()
    except Exception as erreur:
        return f"impossible à lire ({erreur})"
    return "identique à index.html" if en_ligne == fichiers.get("index.html") else "DIFFÉRENTE de index.html"


def main():
    p = argparse.ArgumentParser(description="Mise en ligne de site/ (essai à blanc sans --envoyer).")
    p.add_argument("--envoyer", action="store_true", help="envoyer pour de bon les fichiers nouveaux ou modifiés")
    p.add_argument("--supprimer", action="store_true", help="avec --envoyer : retirer du serveur ce qui n'est plus dans site/")
    p.add_argument("--methode", choices=["ssh", "ftp"], default="ssh")
    args = p.parse_args()
    if args.supprimer and not args.envoyer:
        p.error("--supprimer ne s'emploie qu'avec --envoyer")

    acces = lire_acces()
    fichiers, modifs = site_enregistre()
    if modifs:
        print("Attention : site/ contient des changements non enregistrés dans git. Ils ne partent pas en ligne :")
        print("  " + modifs.replace("\n", "\n  "))
        if args.envoyer:
            sys.exit("Envoi refusé : enregistrer (commit) ou annuler ces changements d'abord.")

    serveur = (ParSSH if args.methode == "ssh" else ParFTP)(acces)
    distant = serveur.lister()
    envoyer = {c: o for c, o in sorted(fichiers.items()) if not serveur.pareil(distant, c, o)}
    en_trop = sorted(c for c in set(distant) - set(fichiers) if not c.startswith(PROTEGES))

    print(f"Méthode : {serveur.nom}. Dossier du serveur : {acces['dossier']}")
    print(f"Dans le dépôt : {len(fichiers)} fichiers. Sur le serveur : {len(distant)} fichiers.")
    print(f"\nÀ envoyer : {len(envoyer)}")
    for chemin in envoyer:
        print(f"  {'nouveau ' if chemin not in distant else 'modifié '} {chemin}")
    print(f"\nSur le serveur mais plus dans site/ : {len(en_trop)}")
    for chemin in en_trop:
        print(f"  en trop   {chemin}")
    print(f"\nPage d'accueil en ligne : {accueil_en_ligne(acces, fichiers)}")

    if not args.envoyer:
        print("\nEssai à blanc : rien n'a été envoyé ni supprimé.")
        return
    supprimer = en_trop if args.supprimer else []
    if not envoyer and not supprimer:
        print("\nRien à faire : le serveur est à jour.")
        return
    serveur.appliquer(envoyer, supprimer)
    print(f"\nEnvoyés : {len(envoyer)}. Supprimés : {len(supprimer)}.")

    # Contrôle : on relit le serveur après coup.
    distant = serveur.lister()
    restants = [c for c, o in fichiers.items() if not serveur.pareil(distant, c, o)]
    print(f"Contrôle après envoi : {'tout est à jour' if not restants else f'{len(restants)} fichier(s) encore différents : ' + ', '.join(restants[:5])}.")
    print(f"Page d'accueil en ligne : {accueil_en_ligne(acces, fichiers)}")
    if restants:
        sys.exit(1)


if __name__ == "__main__":
    main()

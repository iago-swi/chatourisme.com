"""Le lanceur de l'outil de saisie : une petite fenêtre de choix, puis la page s'ouvre.

On le lance par l'icône « Chatourisme, nouvel article » du bureau. Il demande :
  - publier pour de bon, ou faire un essai qui ne sort pas de l'ordinateur ;
  - reprendre le brouillon en cours, ou repartir de zéro ;
  - ouvrir ou non la page dans le navigateur.
Si l'outil tourne déjà, il propose de rouvrir sa page ou de l'arrêter.
"""
import json
import os
import subprocess
import sys
import tkinter as tk
import urllib.request
import webbrowser
from pathlib import Path
from tkinter import ttk

RACINE = Path(__file__).resolve().parent.parent
ADRESSE = "http://localhost:8142"
BROUILLONS = RACINE / "contenu" / "brouillons"
SANS_FENETRE = {"creationflags": subprocess.CREATE_NO_WINDOW} if os.name == "nt" else {}
ENCRE, DOUX, ROUX, FOND = "#1D2740", "#58627A", "#B35C1E", "#FFFFFF"


def etat_de_l_outil():
    """Ce que dit l'outil s'il tourne déjà, sinon None."""
    try:
        return json.load(urllib.request.urlopen(ADRESSE + "/api/brouillon", timeout=1.5))
    except Exception:
        return None


def branche():
    try:
        return subprocess.run(["git", "-C", str(RACINE), "branch", "--show-current"], capture_output=True, text=True, **SANS_FENETRE).stdout.strip()
    except Exception:
        return ""


def brouillon_en_cours():
    """Une phrase sur le brouillon commencé, ou None s'il n'y en a pas."""
    try:
        b = json.loads((BROUILLONS / (BROUILLONS / "courant.txt").read_text().strip() / "brouillon.json").read_text(encoding="utf-8"))
    except Exception:
        return None
    n = len(b.get("photos", []))
    if not (n or b.get("notes") or b.get("titre")):
        return None
    morceaux = [f"{n} photo{'s' if n > 1 else ''}" if n else "sans photo"]
    if b.get("titre"):
        morceaux.append(f"« {b['titre']} »")
    elif b.get("lieu"):
        morceaux.append(b["lieu"])
    return ", ".join(morceaux)


def demarrer(essai, nouveau, navigateur):
    python = Path(sys.executable).with_name("pythonw.exe") if os.name == "nt" else Path(sys.executable)
    commande = [str(python if python.exists() else sys.executable), str(RACINE / "outils" / "saisie.py")]
    commande += (["--essai"] if essai else []) + (["--nouveau"] if nouveau else []) + ([] if navigateur else ["--sans-navigateur"])
    detache = {"creationflags": subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {}
    subprocess.Popen(commande, cwd=RACINE, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **detache)


class Lanceur(tk.Tk):
    def __init__(self):
        try:  # texte net sur les écrans où Windows agrandit l'affichage
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
        super().__init__()
        self.title("Chatourisme")
        self.configure(bg=FOND, padx=26, pady=22)
        self.resizable(False, False)
        try:
            self.iconbitmap(RACINE / "outils" / "saisie" / "icone.ico")
        except Exception:
            pass
        style = ttk.Style(self)
        style.theme_use("clam")
        base = ("Segoe UI", 11)
        style.configure(".", background=FOND, foreground=ENCRE, font=base)
        style.configure("Titre.TLabel", font=("Georgia", 19), foreground=ENCRE)
        style.configure("Rubrique.TLabel", font=("Segoe UI", 11, "bold"))
        style.configure("Aide.TLabel", foreground=DOUX, font=("Segoe UI", 10))
        style.configure("TRadiobutton", background=FOND, focuscolor=ROUX)
        style.configure("TCheckbutton", background=FOND, focuscolor=ROUX)
        style.map("TRadiobutton", background=[("active", FOND)], foreground=[("disabled", "#98A2B3")])
        style.map("TCheckbutton", background=[("active", FOND)])
        style.configure("Fort.TButton", background=ROUX, foreground="#FFFFFF", font=("Segoe UI", 11, "bold"), padding=(18, 7), borderwidth=0)
        style.map("Fort.TButton", background=[("active", ENCRE), ("focus", ROUX)])
        style.configure("TButton", padding=(14, 7))
        self.cadre = ttk.Frame(self)
        self.cadre.pack()
        self.bind("<Escape>", lambda e: self.destroy())
        self.afficher()
        self.update_idletasks()
        self.geometry(f"+{(self.winfo_screenwidth() - self.winfo_width()) // 2}+{(self.winfo_screenheight() - self.winfo_height()) // 3}")

    def afficher(self):
        for enfant in self.cadre.winfo_children():
            enfant.destroy()
        self.unbind("<Return>")
        ttk.Label(self.cadre, text="Nouvel article", style="Titre.TLabel").pack(anchor="w")
        ouvert = etat_de_l_outil()
        (self.deja_ouvert if ouvert else self.choix)(ouvert)

    def rubrique(self, titre):
        ttk.Label(self.cadre, text=titre, style="Rubrique.TLabel").pack(anchor="w", pady=(18, 4))

    def aide(self, texte):
        ttk.Label(self.cadre, text=texte, style="Aide.TLabel", wraplength=430, justify="left").pack(anchor="w", pady=(2, 0))

    # ── L'outil tourne déjà : on ne peut que rouvrir sa page ou l'arrêter ──
    def deja_ouvert(self, etat):
        mode = "en mode essai : rien n’est publié" if etat.get("essai") else "prêt à publier pour de bon"
        self.aide(f"L’outil est déjà ouvert, {mode}.")
        self.aide("Pour changer de mode, arrêtez-le, puis rouvrez-le.")
        boutons = ttk.Frame(self.cadre)
        boutons.pack(anchor="w", pady=(22, 0))
        ouvrir = ttk.Button(boutons, text="Ouvrir sa page", style="Fort.TButton", command=lambda: (webbrowser.open(ADRESSE), self.destroy()))
        ouvrir.pack(side="left")
        ttk.Button(boutons, text="Arrêter l’outil", command=self.arreter).pack(side="left", padx=10)
        ttk.Button(boutons, text="Fermer", command=self.destroy).pack(side="left")
        ouvrir.focus_set()
        self.bind("<Return>", lambda e: ouvrir.invoke())

    def arreter(self):
        try:
            reponse = urllib.request.urlopen(urllib.request.Request(ADRESSE + "/api/quitter", data=b"", method="POST"), timeout=5)
            json.load(reponse)
        except Exception:
            self.aide("Une publication est en cours : attendez qu’elle se termine, puis réessayez.")
            return
        self.after(700, self.afficher)

    # ── L'outil est arrêté : les choix avant de l'ouvrir ──
    def choix(self, _):
        actuelle = branche()
        publication_possible = actuelle == "main"
        self.essai = tk.BooleanVar(value=not publication_possible)
        self.nouveau = tk.BooleanVar(value=False)
        self.navigateur = tk.BooleanVar(value=True)

        self.rubrique("Publication")
        reel = ttk.Radiobutton(self.cadre, text="Publier pour de bon sur chatourisme.com", variable=self.essai, value=False)
        reel.pack(anchor="w")
        ttk.Radiobutton(self.cadre, text="Essai : tout se passe sur cet ordinateur, rien n’est publié", variable=self.essai, value=True).pack(anchor="w")
        if not publication_possible:
            reel.state(["disabled"])
            self.aide(f"Une nouvelle version du site est en préparation (branche « {actuelle or 'inconnue'} »). "
                      "Tant qu’elle n’est pas publiée, seul l’essai est possible.")

        self.rubrique("Brouillon")
        en_cours = brouillon_en_cours()
        if en_cours:
            ttk.Radiobutton(self.cadre, text=f"Reprendre le brouillon en cours ({en_cours})", variable=self.nouveau, value=False).pack(anchor="w")
            ttk.Radiobutton(self.cadre, text="Repartir de zéro", variable=self.nouveau, value=True).pack(anchor="w")
            self.aide("Repartir de zéro efface le brouillon. Les photos déjà déposées restent sur l’ordinateur.")
        else:
            self.aide("Aucun brouillon en cours : la page s’ouvrira vide.")

        self.rubrique("Affichage")
        ttk.Checkbutton(self.cadre, text="Ouvrir la page dans le navigateur", variable=self.navigateur).pack(anchor="w")

        boutons = ttk.Frame(self.cadre)
        boutons.pack(anchor="w", pady=(24, 0))
        ouvrir = ttk.Button(boutons, text="Ouvrir l’outil", style="Fort.TButton", command=self.ouvrir)
        ouvrir.pack(side="left")
        ttk.Button(boutons, text="Annuler", command=self.destroy).pack(side="left", padx=10)
        ouvrir.focus_set()
        self.bind("<Return>", lambda e: ouvrir.invoke())

    def ouvrir(self):
        demarrer(self.essai.get(), self.nouveau.get(), self.navigateur.get())
        self.destroy()


if __name__ == "__main__":
    Lanceur().mainloop()

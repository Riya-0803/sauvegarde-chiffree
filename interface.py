import getpass
import io
import os
import runpy
import tkinter as tk
from contextlib import redirect_stdout
from pathlib import Path
from tkinter import simpledialog

os.chdir(Path(__file__).resolve().parent)

getpass.getpass = lambda texte="": simpledialog.askstring(
    "Mot de passe", texte, show="*") or ""


def afficher(message, couleur):
    statut.config(text=message, fg=couleur)


def actualiser():
    liste.delete(0, tk.END)
    for f in sorted(Path("sauvegardes").glob("*.enc"), reverse=True):
        liste.insert(tk.END, f"  {f.name}   ({f.stat().st_size} octets)")


def lancer(script):
    afficher("Traitement en cours...", "#555555")
    fenetre.update()
    sortie = io.StringIO()
    try:
        with redirect_stdout(sortie):
            runpy.run_path(str(Path(script).resolve()))
        message = sortie.getvalue().strip()
        echec = message.startswith(("REFUS", "Erreur"))
        afficher(message, "#c0392b" if echec else "#1e8449")
    except Exception as erreur:
        afficher(f"Erreur : {erreur}", "#c0392b")
    actualiser()


fenetre = tk.Tk()
fenetre.title("Sauvegarde sécurisée")
fenetre.geometry("680x470")
fenetre.configure(bg="#f4f6f8")

entete = tk.Frame(fenetre, bg="#1f3a5f", pady=16)
entete.pack(fill="x")
tk.Label(entete, text="Sauvegarde sécurisée", font=("Segoe UI", 18, "bold"),
         bg="#1f3a5f", fg="white").pack()
tk.Label(entete, text="Chiffrement AES-256 et contrôle d'intégrité SHA-256",
         font=("Segoe UI", 10), bg="#1f3a5f", fg="#cfd8e3").pack()

barre = tk.Frame(fenetre, bg="#f4f6f8", pady=18)
barre.pack()
BOUTONS = [
    ("Sauvegarder", "sauvegarde.py", "#2563eb"),
    ("Restaurer", "restauration.py", "#1e8449"),
    ("Simuler une attaque", "attaque.py", "#c0392b"),
]
for texte, script, couleur in BOUTONS:
    tk.Button(barre, text=texte, width=19, pady=8, relief="flat",
              bg=couleur, fg="white", font=("Segoe UI", 10, "bold"),
              cursor="hand2",
              command=lambda s=script: lancer(s)).pack(side="left", padx=8)

tk.Label(fenetre, text="Sauvegardes disponibles", bg="#f4f6f8",
         font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=30)
liste = tk.Listbox(fenetre, height=6, font=("Consolas", 10), relief="flat")
liste.pack(fill="x", padx=30, pady=6)

statut = tk.Label(fenetre, bg="white", font=("Segoe UI", 10),
                  wraplength=600, pady=14)
statut.pack(fill="x", padx=30, pady=10)

afficher("Prêt.", "#555555")
actualiser()
fenetre.mainloop()
import hashlib
import io
import json
import os
import tarfile
from datetime import datetime
from getpass import getpass
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

os.chdir(Path(__file__).resolve().parent)

DOSSIER_SOURCE = Path("donnees")
DOSSIER_SAUVEGARDES = Path("sauvegardes")
MANIFESTE = DOSSIER_SAUVEGARDES / "manifeste.json"
JOURNAL = Path("journal.txt")
ITERATIONS = 600_000
NOMBRE_A_GARDER = 5


def ecrire_journal(message):
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with JOURNAL.open("a", encoding="utf-8") as f:
        f.write(f"{date} - {message}\n")


def rotation():
    manifeste = json.loads(MANIFESTE.read_text())
    for ancien in sorted(DOSSIER_SAUVEGARDES.glob("*.enc"))[:-NOMBRE_A_GARDER]:
        ancien.unlink()
        manifeste.pop(ancien.name, None)
        ecrire_journal(f"Supprimée : {ancien.name}")
    MANIFESTE.write_text(json.dumps(manifeste, indent=4))


def lire_mot_de_passe():
    mot_de_passe = os.environ.get("SAUVEGARDE_MDP")
    if mot_de_passe:
        return mot_de_passe
    mot_de_passe = getpass("Mot de passe : ")
    if mot_de_passe and mot_de_passe == getpass("Confirmez : "):
        return mot_de_passe
    return None


def sauvegarder():
    if not DOSSIER_SOURCE.is_dir():
        print("Erreur : le dossier 'donnees' n'existe pas.")
        return

    mot_de_passe = lire_mot_de_passe()
    if mot_de_passe is None:
        print("Erreur : mot de passe vide ou différent.")
        return

    memoire = io.BytesIO()
    with tarfile.open(fileobj=memoire, mode="w:gz") as tar:
        tar.add(DOSSIER_SOURCE, arcname=DOSSIER_SOURCE.name)

    sel = os.urandom(16)
    nonce = os.urandom(12)
    cle = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, ITERATIONS)
    contenu = sel + nonce + AESGCM(cle).encrypt(nonce, memoire.getvalue(), None)

    DOSSIER_SAUVEGARDES.mkdir(exist_ok=True)
    date = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    fichier = DOSSIER_SAUVEGARDES / f"sauvegarde_{date}.tar.gz.enc"
    fichier.write_bytes(contenu)

    manifeste = json.loads(MANIFESTE.read_text()) if MANIFESTE.exists() else {}
    manifeste[fichier.name] = hashlib.sha256(contenu).hexdigest()
    MANIFESTE.write_text(json.dumps(manifeste, indent=4))

    print("Sauvegarde chiffrée :", fichier.name)
    ecrire_journal(f"Créée : {fichier.name}")
    rotation()


sauvegarder()
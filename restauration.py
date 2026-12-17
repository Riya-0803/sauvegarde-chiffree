import hashlib
import io
import json
import tarfile
from getpass import getpass
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

DOSSIER_SAUVEGARDES = Path("sauvegardes")
DOSSIER_RESTAURATION = Path("restauration")
MANIFESTE = DOSSIER_SAUVEGARDES / "manifeste.json"
ITERATIONS = 600_000


def restaurer():
    fichiers = sorted(DOSSIER_SAUVEGARDES.glob("*.enc"))
    if not fichiers or not MANIFESTE.exists():
        print("Erreur : sauvegarde ou manifeste introuvable.")
        return

    fichier = fichiers[-1]  # la sauvegarde la plus récente
    contenu = fichier.read_bytes()

    # 1. Vérifier l'empreinte SHA-256
    manifeste = json.loads(MANIFESTE.read_text())
    if hashlib.sha256(contenu).hexdigest() != manifeste.get(fichier.name):
        print("REFUS : la sauvegarde a été modifiée ou n'est pas dans le manifeste.")
        return

    # 2. Déchiffrer
    mot_de_passe = getpass("Mot de passe : ")
    sel, nonce, donnees = contenu[:16], contenu[16:28], contenu[28:]
    cle = hashlib.pbkdf2_hmac("sha256", mot_de_passe.encode(), sel, ITERATIONS)
    try:
        archive = AESGCM(cle).decrypt(nonce, donnees, None)
    except InvalidTag:
        print("REFUS : mot de passe incorrect ou fichier falsifié.")
        return

    # 3. Extraire les fichiers
    with tarfile.open(fileobj=io.BytesIO(archive), mode="r:gz") as tar:
        tar.extractall(DOSSIER_RESTAURATION, filter="data")

    print("Restauration réussie dans le dossier :", DOSSIER_RESTAURATION)


restaurer()
from pathlib import Path

fichier = sorted(Path("sauvegardes").glob("*.enc"))[-1]
contenu = bytearray(fichier.read_bytes())
contenu[-1] ^= 1  # modifie le dernier octet
fichier.write_bytes(contenu)
print("Fichier modifié :", fichier)
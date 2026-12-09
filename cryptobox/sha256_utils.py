"""Brique 3B : Empreintes SHA-256 (bibliothèque standard hashlib)."""

import hashlib
import itertools
import string
from pathlib import Path

TAILLE_BLOC = 65536


def sha256_texte(texte: str) -> str:
    """Calcule l'empreinte SHA-256 hexadécimale d'une chaîne UTF-8."""
    return hashlib.sha256(texte.encode("utf-8")).hexdigest()


def sha256_fichier(chemin: str | Path) -> str:
    """Calcule l'empreinte SHA-256 d'un fichier lu par blocs."""
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        while bloc := f.read(TAILLE_BLOC):
            h.update(bloc)
    return h.hexdigest()


def comparer_fichiers(chemin1: str | Path, chemin2: str | Path) -> tuple[bool, str, str]:
    """Compare deux fichiers via leur empreinte SHA-256 : (identiques, hash1, hash2)."""
    h1 = sha256_fichier(chemin1)
    h2 = sha256_fichier(chemin2)
    return (h1 == h2), h1, h2


def retrouver_mot_de_passe(empreinte_cible: str, longueur: int = 4) -> str | None:
    """Teste toutes les combinaisons de lettres majuscules A..Z de longueur donnée."""
    cible = empreinte_cible.strip().lower()
    for tuple_lettres in itertools.product(string.ascii_uppercase, repeat=longueur):
        candidat = "".join(tuple_lettres)
        if hashlib.sha256(candidat.encode("utf-8")).hexdigest() == cible:
            return candidat
    return None

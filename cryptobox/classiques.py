"""Brique 1 : Chiffrements classiques (César, Substitution, Transposition)."""

import random
import warnings

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def normaliser_majuscules(texte: str) -> str:
    """Conserve les lettres A-Z en majuscules et signale les caractères ignorés."""
    maj = texte.upper()
    ignores = [c for c in maj if c not in ALPHABET]
    if ignores:
        apercu = "".join(dict.fromkeys(ignores))
        warnings.warn(
            f"Caractères non-lettres ignorés ({len(ignores)}) : {apercu!r}",
            UserWarning,
            stacklevel=2,
        )
    return "".join(c for c in maj if c in ALPHABET)


# --- César -------------------------------------------------------------------

def cesar_chiffrer(message: str, k: int) -> str:
    """Chiffre avec César : C = (M + k) mod 26."""
    msg = normaliser_majuscules(message)
    k = k % 26
    return "".join(ALPHABET[(ALPHABET.index(c) + k) % 26] for c in msg)


def cesar_dechiffrer(chiffre: str, k: int) -> str:
    """Déchiffre César : M = (C - k) mod 26."""
    return cesar_chiffrer(chiffre, -k)


def cesar_force_brute(chiffre: str) -> list[tuple[int, str]]:
    """Teste les 25 clés possibles (1 à 25) et renvoie (k, texte_clair)."""
    return [(k, cesar_dechiffrer(chiffre, k)) for k in range(1, 26)]


# --- Substitution monoalphabétique -------------------------------------------

def valider_cle_substitution(cle: str) -> str:
    """Vérifie que la clé est une permutation exacte des 26 lettres A-Z."""
    cle = cle.strip().upper()
    if len(cle) != 26 or set(cle) != set(ALPHABET):
        raise ValueError("La clé de substitution doit contenir les 26 lettres A-Z exactement une fois.")
    return cle


def generer_cle_substitution() -> str:
    """Génère une clé aléatoire de 26 lettres."""
    lettres = list(ALPHABET)
    random.shuffle(lettres)
    return "".join(lettres)


def substitution_chiffrer(message: str, cle: str) -> str:
    """Remplace A par cle[0], B par cle[1], etc."""
    cle = valider_cle_substitution(cle)
    msg = normaliser_majuscules(message)
    return "".join(cle[ALPHABET.index(c)] for c in msg)


def substitution_dechiffrer(chiffre: str, cle: str) -> str:
    """Opération inverse de substitution_chiffrer."""
    cle = valider_cle_substitution(cle)
    msg = normaliser_majuscules(chiffre)
    return "".join(ALPHABET[cle.index(c)] for c in msg)


# --- Transposition par colonnes ----------------------------------------------

def _ordre_colonnes(mot_cle: str) -> list[int]:
    """Renvoie les indices de colonnes triés selon l'ordre alphabétique du mot-clé."""
    mot_cle = normaliser_majuscules(mot_cle)
    if not mot_cle:
        raise ValueError("Le mot-clé de transposition ne doit pas être vide.")
    return sorted(range(len(mot_cle)), key=lambda i: (mot_cle[i], i))


def transposition_chiffrer(message: str, mot_cle: str) -> str:
    """Écrit le message en lignes, complète par 'X', lit colonne par colonne."""
    msg = normaliser_majuscules(message)
    mot_cle = normaliser_majuscules(mot_cle)
    nb_cols = len(mot_cle)
    if nb_cols == 0:
        raise ValueError("Le mot-clé de transposition ne doit pas être vide.")

    while len(msg) % nb_cols != 0:
        msg += "X"

    nb_lignes = len(msg) // nb_cols
    ordre = _ordre_colonnes(mot_cle)
    return "".join(msg[ligne * nb_cols + col] for col in ordre for ligne in range(nb_lignes))


def transposition_dechiffrer(chiffre: str, mot_cle: str) -> str:
    """Reconstruit la grille colonne par colonne et lit ligne par ligne."""
    msg = normaliser_majuscules(chiffre)
    mot_cle = normaliser_majuscules(mot_cle)
    nb_cols = len(mot_cle)
    if nb_cols == 0 or len(msg) % nb_cols != 0:
        raise ValueError("Longueur du message chiffré incompatible avec le mot-clé.")

    nb_lignes = len(msg) // nb_cols
    ordre = _ordre_colonnes(mot_cle)
    grille = [[""] * nb_cols for _ in range(nb_lignes)]

    idx = 0
    for col in ordre:
        for ligne in range(nb_lignes):
            grille[ligne][col] = msg[idx]
            idx += 1

    return "".join("".join(ligne) for ligne in grille)

"""Brique 3A : RSA jouet codé à la main (sans bibliothèque RSA ni pow(m, e, n))."""

from cryptobox.classiques import normaliser_majuscules

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def verifier_e(e: int, phi: int) -> bool:
    """Vérifie qu'aucun entier de 2 à e ne divise à la fois e et phi."""
    if e < 2 or e >= phi:
        return False
    for diviseur in range(2, e + 1):
        if e % diviseur == 0 and phi % diviseur == 0:
            return False
    return True


def trouver_d(e: int, phi: int) -> int:
    """Cherche d = 1, 2, 3... tel que (e * d) mod phi == 1."""
    for d in range(1, phi + 1):
        if (e * d) % phi == 1:
            return d
    raise ValueError(f"Aucun inverse modulaire trouvé pour e={e}, phi={phi}.")


def fabriquer_cles(p: int, q: int, e: int) -> tuple[int, int, int]:
    """Calcule n = p * q, phi = (p - 1) * (q - 1), vérifie e et renvoie (n, phi, d)."""
    if p < 2 or q < 2 or p == q:
        raise ValueError("p et q doivent être deux entiers premiers distincts.")
    n = p * q
    phi = (p - 1) * (q - 1)
    if not verifier_e(e, phi):
        raise ValueError(f"L'exposant e={e} n'est pas premier avec phi={phi}.")
    d = trouver_d(e, phi)
    return n, phi, d


def puissance_mod(m: int, exposant: int, n: int) -> int:
    """Calcule (m^exposant) mod n par multiplications successives (sans pow)."""
    if exposant < 0:
        raise ValueError("L'exposant doit être positif ou nul.")
    if n <= 0:
        raise ValueError("Le module n doit être strictement positif.")
    r = 1
    base = m % n
    for _ in range(exposant):
        r = (r * base) % n
    return r


def rsa_chiffrer_nombre(m: int, e: int, n: int) -> int:
    """Chiffre un entier m : c = puissance_mod(m, e, n)."""
    return puissance_mod(m, e, n)


def rsa_dechiffrer_nombre(c: int, d: int, n: int) -> int:
    """Déchiffre un entier c : m = puissance_mod(c, d, n)."""
    return puissance_mod(c, d, n)


def rsa_chiffrer_mot(mot: str, e: int, n: int) -> list[int]:
    """Chiffre un mot lettre par lettre (A=0 ... Z=25). Exige n > 25."""
    if n <= 25:
        raise ValueError("Il faut n > 25 pour chiffrer les lettres A=0..Z=25.")
    mot_propre = normaliser_majuscules(mot)
    return [rsa_chiffrer_nombre(ALPHABET.index(c), e, n) for c in mot_propre]


def rsa_dechiffrer_mot(chiffres: list[int], d: int, n: int) -> str:
    """Déchiffre une liste d'entiers en lettres (A=0 ... Z=25)."""
    lettres = []
    for c in chiffres:
        m = rsa_dechiffrer_nombre(c, d, n)
        if not 0 <= m < 26:
            raise ValueError(f"Valeur déchiffrée hors plage A-Z (0..25) : {m}")
        lettres.append(ALPHABET[m])
    return "".join(lettres)


def factoriser_n(n: int) -> tuple[int, int]:
    """Retrouve p et q en testant les diviseurs de n (2, 3, 4...)."""
    if n < 4:
        raise ValueError("n doit être composé (>= 4).")
    for p in range(2, n):
        if n % p == 0:
            return p, n // p
    raise ValueError(f"Impossible de factoriser n={n} (nombre premier ?).")


def casser_rsa_mot(chiffres: list[int], n: int, e: int) -> tuple[int, int, int, int, str]:
    """Casse une clé publique (n, e) : factorise n, recalcule phi et d, puis déchiffre."""
    p, q = factoriser_n(n)
    phi = (p - 1) * (q - 1)
    d = trouver_d(e, phi)
    mot = rsa_dechiffrer_mot(chiffres, d, n)
    return p, q, phi, d, mot

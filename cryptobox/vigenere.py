"""Brique 2 : Chiffrement de Vigenère et cassage par analyse fréquentielle."""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

# Fréquences approximatives des lettres en français (A-Z)
FREQ_FR = [
    0.0764, 0.0090, 0.0326, 0.0367, 0.1472, 0.0107, 0.0087, 0.0074, 0.0753,
    0.0061, 0.0005, 0.0546, 0.0297, 0.0709, 0.0580, 0.0252, 0.0136, 0.0669,
    0.0795, 0.0724, 0.0631, 0.0184, 0.0007, 0.0043, 0.0013, 0.0033,
]


def _valider_cle(cle: str) -> str:
    cle_propre = "".join(c for c in cle.upper() if c in ALPHABET)
    if not cle_propre:
        raise ValueError("La clé Vigenère doit contenir au moins une lettre A-Z.")
    return cle_propre


def vigenere_chiffrer(message: str, cle: str) -> str:
    """Chiffre avec Vigenère ; les caractères non alphabétiques sont recopiés sans avancer la clé."""
    cle = _valider_cle(cle)
    resultat = []
    idx_cle = 0
    for c in message.upper():
        if c in ALPHABET:
            decalage = ALPHABET.index(cle[idx_cle % len(cle)])
            resultat.append(ALPHABET[(ALPHABET.index(c) + decalage) % 26])
            idx_cle += 1
        else:
            resultat.append(c)
    return "".join(resultat)


def vigenere_dechiffrer(chiffre: str, cle: str) -> str:
    """Déchiffre Vigenère en conservant espaces et ponctuation."""
    cle = _valider_cle(cle)
    resultat = []
    idx_cle = 0
    for c in chiffre.upper():
        if c in ALPHABET:
            decalage = ALPHABET.index(cle[idx_cle % len(cle)])
            resultat.append(ALPHABET[(ALPHABET.index(c) - decalage) % 26])
            idx_cle += 1
        else:
            resultat.append(c)
    return "".join(resultat)


def _chi2_cesar(colonne: str, decalage: int) -> float:
    """Mesure l'écart chi-carré entre la colonne décalée et le français."""
    n = len(colonne)
    if n == 0:
        return float("inf")
    comptes = [0] * 26
    for c in colonne:
        comptes[(ALPHABET.index(c) - decalage) % 26] += 1
    score = 0.0
    for i in range(26):
        attendu = n * FREQ_FR[i]
        if attendu > 0:
            diff = comptes[i] - attendu
            score += (diff * diff) / attendu
    return score


def casser_vigenere_longueur(chiffre: str, longueur_cle: int) -> tuple[str, str]:
    """Retrouve la clé probable d'une longueur donnée et déchiffre le message."""
    if longueur_cle <= 0:
        raise ValueError("La longueur de clé doit être strictement positive.")

    lettres = [c for c in chiffre.upper() if c in ALPHABET]
    if not lettres:
        raise ValueError("Le message ne contient aucune lettre A-Z.")

    cle_trouvee = []
    for pos in range(longueur_cle):
        colonne = "".join(lettres[i] for i in range(pos, len(lettres), longueur_cle))
        meilleur_k = min(range(26), key=lambda k: _chi2_cesar(colonne, k))
        cle_trouvee.append(ALPHABET[meilleur_k])

    cle = "".join(cle_trouvee)
    return cle, vigenere_dechiffrer(chiffre, cle)


def indice_coincidence(texte: str) -> float:
    """Calcule l'indice de coïncidence sur les lettres A-Z."""
    lettres = [c for c in texte.upper() if c in ALPHABET]
    n = len(lettres)
    if n < 2:
        return 0.0
    comptes = [0] * 26
    for c in lettres:
        comptes[ALPHABET.index(c)] += 1
    return sum(c * (c - 1) for c in comptes) / (n * (n - 1))


def estimer_longueur_cle(chiffre: str, max_longueur: int = 16) -> int:
    """Estime la longueur de clé en privilégiant la plus petite longueur à fort IC."""
    lettres = "".join(c for c in chiffre.upper() if c in ALPHABET)
    if len(lettres) < 2:
        return 1

    limite = min(max_longueur, max(1, len(lettres) // 2))
    scores: list[tuple[int, float]] = []
    for l in range(1, limite + 1):
        ics = [indice_coincidence(lettres[i::l]) for i in range(l)]
        scores.append((l, sum(ics) / l))

    meilleur_ic = max(ic for _, ic in scores)
    seuil = max(0.055, meilleur_ic * 0.85)
    for l, ic in scores:
        if ic >= seuil:
            return l
    return max(scores, key=lambda item: item[1])[0]

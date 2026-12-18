"""Point d'entrée terminal pour CryptoBox (Briques 1, 2, 3 et 4)."""

import sys
import warnings

from cryptobox.biometrie import comparer_dossier, formater_tableau_markdown

from cryptobox.classiques import (
    cesar_chiffrer,
    cesar_dechiffrer,
    cesar_force_brute,
    generer_cle_substitution,
    substitution_chiffrer,
    substitution_dechiffrer,
    transposition_chiffrer,
    transposition_dechiffrer,
)
from cryptobox.rsa_jouet import (
    casser_rsa_mot,
    fabriquer_cles,
    rsa_chiffrer_mot,
    rsa_chiffrer_nombre,
    rsa_dechiffrer_mot,
    rsa_dechiffrer_nombre,
)
from cryptobox.sha256_utils import (
    comparer_fichiers,
    retrouver_mot_de_passe,
    sha256_fichier,
    sha256_texte,
)
from cryptobox.vigenere import (
    casser_vigenere_longueur,
    estimer_longueur_cle,
    vigenere_chiffrer,
    vigenere_dechiffrer,
)


def _lire_liste_entiers(invite: str) -> list[int]:
    brut = input(invite).replace(",", " ").split()
    return [int(x) for x in brut]


def menu_brique1() -> None:
    while True:
        print("\n[Brique 1 : Chiffrements classiques]")
        print("1. César (chiffrer)")
        print("2. César (déchiffrer)")
        print("3. César (force brute 1..25)")
        print("4. Substitution (générer une clé)")
        print("5. Substitution (chiffrer)")
        print("6. Substitution (déchiffrer)")
        print("7. Transposition par colonnes (chiffrer)")
        print("8. Transposition par colonnes (déchiffrer)")
        print("0. Retour")
        choix = input("Choix : ").strip()

        try:
            if choix == "0":
                return
            elif choix == "1":
                msg = input("Message : ")
                k = int(input("Clé k : "))
                print("Résultat :", cesar_chiffrer(msg, k))
            elif choix == "2":
                msg = input("Message chiffré : ")
                k = int(input("Clé k : "))
                print("Résultat :", cesar_dechiffrer(msg, k))
            elif choix == "3":
                msg = input("Message chiffré : ")
                for k, clair in cesar_force_brute(msg):
                    print(f"k={k:2d} : {clair}")
            elif choix == "4":
                print("Clé générée :", generer_cle_substitution())
            elif choix == "5":
                msg = input("Message : ")
                cle = input("Clé (26 lettres) : ")
                print("Résultat :", substitution_chiffrer(msg, cle))
            elif choix == "6":
                msg = input("Message chiffré : ")
                cle = input("Clé (26 lettres) : ")
                print("Résultat :", substitution_dechiffrer(msg, cle))
            elif choix == "7":
                msg = input("Message : ")
                mot_cle = input("Mot-clé : ")
                print("Résultat :", transposition_chiffrer(msg, mot_cle))
            elif choix == "8":
                msg = input("Message chiffré : ")
                mot_cle = input("Mot-clé : ")
                print("Résultat :", transposition_dechiffrer(msg, mot_cle))
            else:
                print("Choix invalide.")
        except ValueError as err:
            print("Erreur :", err)


def menu_brique2() -> None:
    while True:
        print("\n[Brique 2 : Vigenère]")
        print("1. Vigenère (chiffrer)")
        print("2. Vigenère (déchiffrer)")
        print("3. Casser Vigenère (longueur connue)")
        print("4. Casser Vigenère (longueur estimée automatiquement)")
        print("0. Retour")
        choix = input("Choix : ").strip()

        try:
            if choix == "0":
                return
            elif choix == "1":
                msg = input("Message : ")
                cle = input("Clé : ")
                print("Résultat :", vigenere_chiffrer(msg, cle))
            elif choix == "2":
                msg = input("Message chiffré : ")
                cle = input("Clé : ")
                print("Résultat :", vigenere_dechiffrer(msg, cle))
            elif choix == "3":
                msg = input("Message chiffré : ")
                l = int(input("Longueur de clé : "))
                cle, clair = casser_vigenere_longueur(msg, l)
                print(f"Clé probable : {cle}")
                print(f"Texte        : {clair}")
            elif choix == "4":
                msg = input("Message chiffré : ")
                l = estimer_longueur_cle(msg)
                cle, clair = casser_vigenere_longueur(msg, l)
                print(f"Longueur estimée : {l}")
                print(f"Clé probable     : {cle}")
                print(f"Texte            : {clair}")
            else:
                print("Choix invalide.")
        except ValueError as err:
            print("Erreur :", err)


def menu_brique3_rsa() -> None:
    while True:
        print("\n[Brique 3A : RSA jouet]")
        print("1. Fabriquer les clés (p, q, e)")
        print("2. Chiffrer un nombre")
        print("3. Déchiffrer un nombre")
        print("4. Chiffrer un mot (A=0..Z=25)")
        print("5. Déchiffrer une suite de nombres (A=0..Z=25)")
        print("6. Casser RSA depuis clé publique (n, e)")
        print("0. Retour")
        choix = input("Choix : ").strip()

        try:
            if choix == "0":
                return
            elif choix == "1":
                p = int(input("p : "))
                q = int(input("q : "))
                e = int(input("e : "))
                n, phi, d = fabriquer_cles(p, q, e)
                print(f"n = {n}, phi = {phi}, d = {d}")
            elif choix == "2":
                m = int(input("m : "))
                e = int(input("e : "))
                n = int(input("n : "))
                print("Chiffré :", rsa_chiffrer_nombre(m, e, n))
            elif choix == "3":
                c = int(input("c : "))
                d = int(input("d : "))
                n = int(input("n : "))
                print("Déchiffré :", rsa_dechiffrer_nombre(c, d, n))
            elif choix == "4":
                mot = input("Mot (A-Z) : ")
                e = int(input("e : "))
                n = int(input("n : "))
                print("Chiffré :", " ".join(str(x) for x in rsa_chiffrer_mot(mot, e, n)))
            elif choix == "5":
                chiffres = _lire_liste_entiers("Suite de nombres : ")
                d = int(input("d : "))
                n = int(input("n : "))
                print("Mot déchiffré :", rsa_dechiffrer_mot(chiffres, d, n))
            elif choix == "6":
                chiffres = _lire_liste_entiers("Suite de nombres : ")
                n = int(input("n : "))
                e = int(input("e : "))
                p, q, phi, d, mot = casser_rsa_mot(chiffres, n, e)
                print(f"p = {p}, q = {q}, phi = {phi}, d = {d}")
                print("Mot déchiffré :", mot)
            else:
                print("Choix invalide.")
        except ValueError as err:
            print("Erreur :", err)


def menu_brique3_sha() -> None:
    while True:
        print("\n[Brique 3B : Empreintes SHA-256]")
        print("1. Empreinte SHA-256 d'un texte")
        print("2. Empreinte SHA-256 d'un fichier")
        print("3. Comparer deux fichiers")
        print("4. Retrouver un mot de passe (4 majuscules)")
        print("0. Retour")
        choix = input("Choix : ").strip()

        try:
            if choix == "0":
                return
            elif choix == "1":
                texte = input("Texte : ")
                print("SHA-256 :", sha256_texte(texte))
            elif choix == "2":
                chemin = input("Chemin du fichier : ").strip()
                print("SHA-256 :", sha256_fichier(chemin))
            elif choix == "3":
                c1 = input("Fichier 1 : ").strip()
                c2 = input("Fichier 2 : ").strip()
                identiques, h1, h2 = comparer_fichiers(c1, c2)
                print(f"Fichier 1 : {h1}")
                print(f"Fichier 2 : {h2}")
                print("Verdict   :", "Identiques" if identiques else "Modifiés")
            elif choix == "4":
                cible = input("Empreinte SHA-256 cible : ")
                mdp = retrouver_mot_de_passe(cible, longueur=4)
                print("Mot de passe :", mdp if mdp else "Aucun trouvé")
            else:
                print("Choix invalide.")
        except OSError as err:
            print("Erreur fichier :", err)
        except ValueError as err:
            print("Erreur :", err)


def menu_brique4() -> None:
    print("\n[Brique 4 : Comparaison d'empreintes (TP 4)]")
    trace = input("Chemin vers la trace USB (.png) : ").strip()
    dossier = input("Dossier des empreintes suspects : ").strip()
    try:
        resultats = comparer_dossier(trace, dossier)
        print()
        print(formater_tableau_markdown(resultats))
        meilleur = resultats[0]
        if meilleur.score <= 0.60:
            print(f"\nAucun score > 0.60 (max = {meilleur.score:.4f}) -> INCONNU")
        else:
            print(f"\nCoupable probable : {meilleur.fichier} (score = {meilleur.score:.4f})")
            cle = input("Clé Vigenère associée (Entrée pour ignorer) : ").strip()
            if cle:
                msg = input("Message chiffré : ")
                print("Message déchiffré :", vigenere_dechiffrer(msg, cle))
    except (OSError, ValueError, RuntimeError) as err:
        print("Erreur :", err)


def main() -> int:
    warnings.simplefilter("always", UserWarning)
    while True:
        print("\n=== CryptoBox ===")
        print("1. Brique 1 : Chiffrements classiques (César, Substitution, Transposition)")
        print("2. Brique 2 : Vigenère et cassage")
        print("3. Brique 3A : RSA jouet")
        print("4. Brique 3B : Empreintes SHA-256")
        print("5. Brique 4 : Biométrie (empreintes TP 4)")
        print("0. Quitter")
        choix = input("Choix : ").strip()

        if choix == "0":
            return 0
        elif choix == "1":
            menu_brique1()
        elif choix == "2":
            menu_brique2()
        elif choix == "3":
            menu_brique3_rsa()
        elif choix == "4":
            menu_brique3_sha()
        elif choix == "5":
            menu_brique4()
        else:
            print("Choix invalide.")


if __name__ == "__main__":
    sys.exit(main())

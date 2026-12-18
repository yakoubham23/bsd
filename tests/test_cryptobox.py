"""Tests unitaires pour les trois briques de CryptoBox."""

import tempfile
import unittest
from pathlib import Path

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
    puissance_mod,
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


class TestBrique1Classiques(unittest.TestCase):
    def test_cesar_exemple(self):
        self.assertEqual(cesar_chiffrer("BONJOUR", 3), "ERQMRXU")
        self.assertEqual(cesar_dechiffrer("ERQMRXU", 3), "BONJOUR")

    def test_cesar_force_brute(self):
        resultats = dict(cesar_force_brute("ERQMRXU"))
        self.assertEqual(len(resultats), 25)
        self.assertEqual(resultats[3], "BONJOUR")

    def test_substitution_exemple(self):
        cle = "QWERTYUIOPASDFGHJKLZXCVBNM"
        self.assertEqual(substitution_chiffrer("ATTAQUE", cle), "QZZQJXT")
        self.assertEqual(substitution_dechiffrer("QZZQJXT", cle), "ATTAQUE")

    def test_generer_cle_substitution(self):
        cle = generer_cle_substitution()
        self.assertEqual(len(cle), 26)
        self.assertEqual(len(set(cle)), 26)

    def test_transposition_exemple(self):
        self.assertEqual(
            transposition_chiffrer("RENDEZVOUSAMIDI", "PORTE"),
            "ESIEVMRZANOIDUD",
        )
        self.assertEqual(
            transposition_dechiffrer("ESIEVMRZANOIDUD", "PORTE"),
            "RENDEZVOUSAMIDI",
        )


class TestBrique2Vigenere(unittest.TestCase):
    def test_vigenere_conventions(self):
        clair = "BONJOUR LE MONDE 2026!"
        chiffre = vigenere_chiffrer(clair, "CLE")
        self.assertEqual(vigenere_dechiffrer(chiffre, "CLE"), clair)
        # Vérifie que l'espace et la ponctuation restent intacts
        self.assertEqual(chiffre[7], " ")
        self.assertEqual(chiffre[-1], "!")

    def test_vigenere_casseur(self):
        texte = (
            "LA SECURITE DES DONNEES GENOMIQUES ET DES INFORMATIONS MEDICALES "
            "EST ESSENTIELLE EN BIOINFORMATIQUE MODERNE POUR PROTEGER LES PATIENTS"
        )
        chiffre = vigenere_chiffrer(texte, "BIO")
        self.assertEqual(estimer_longueur_cle(chiffre), 3)
        cle, clair = casser_vigenere_longueur(chiffre, 3)
        self.assertEqual(cle, "BIO")
        self.assertEqual(clair, texte)


class TestBrique3RSA(unittest.TestCase):
    def test_exemples_tp3_petit(self):
        n, phi, d = fabriquer_cles(5, 11, 3)
        self.assertEqual((n, phi, d), (55, 40, 27))
        self.assertEqual(rsa_chiffrer_nombre(9, 3, 55), 14)
        self.assertEqual(rsa_dechiffrer_nombre(14, 27, 55), 9)
        self.assertEqual(rsa_chiffrer_mot("BSD", 3, 55), [1, 2, 27])
        self.assertEqual(rsa_dechiffrer_mot([1, 2, 27], 27, 55), "BSD")

    def test_exemples_tp3_grand(self):
        n, phi, d = fabriquer_cles(61, 53, 17)
        self.assertEqual((n, d), (3233, 2753))
        self.assertEqual(rsa_chiffrer_nombre(65, 17, 3233), 2790)
        self.assertEqual(rsa_dechiffrer_nombre(2790, 2753, 3233), 65)

    def test_puissance_mod_sans_pow(self):
        self.assertEqual(puissance_mod(9, 3, 55), 14)
        self.assertEqual(puissance_mod(65, 0, 3233), 1)

    def test_rsa_mot_et_cassage_synthetique(self):
        n, _, d = fabriquer_cles(61, 53, 17)
        chiffres = rsa_chiffrer_mot("SALUT", 17, n)
        self.assertEqual(rsa_dechiffrer_mot(chiffres, d, n), "SALUT")
        p, q, phi, d_trouve, mot = casser_rsa_mot(chiffres, n, 17)
        self.assertEqual({p, q}, {53, 61})
        self.assertEqual((phi, d_trouve, mot), (3120, d, "SALUT"))

    def test_avertissement_caracteres_non_lettres(self):
        with self.assertWarns(UserWarning):
            self.assertEqual(cesar_chiffrer("BON JOUR!", 3), "ERQMRXU")
        with self.assertWarns(UserWarning):
            self.assertEqual(rsa_chiffrer_mot("B S D!", 3, 55), [1, 2, 27])


class TestBrique3SHA256(unittest.TestCase):
    def test_exemples_tp3(self):
        self.assertEqual(
            sha256_texte("abc"),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        )
        self.assertEqual(
            sha256_texte(""),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        )
        self.assertEqual(
            sha256_texte("BSD"),
            "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93",
        )

    def test_fichiers_identiques_et_modifies(self):
        with tempfile.TemporaryDirectory() as tmp:
            f1 = Path(tmp) / "a.txt"
            f2 = Path(tmp) / "b.txt"
            f3 = Path(tmp) / "c.txt"
            f1.write_text("donnees genomiques", encoding="utf-8")
            f2.write_text("donnees genomiques", encoding="utf-8")
            f3.write_text("donnees modifiees", encoding="utf-8")

            self.assertEqual(sha256_fichier(f1), sha256_texte("donnees genomiques"))
            identiques, _, _ = comparer_fichiers(f1, f2)
            self.assertTrue(identiques)
            differents, _, _ = comparer_fichiers(f1, f3)
            self.assertFalse(differents)

    def test_bruteforce_4_majuscules_synthetique(self):
        cible = sha256_texte("TEST")
        self.assertEqual(retrouver_mot_de_passe(cible, longueur=4), "TEST")


class TestBrique4Biometrie(unittest.TestCase):
    def test_tableau_markdown(self):
        from cryptobox.biometrie import ResultatEmpreinte, formater_tableau_markdown

        table = formater_tableau_markdown(
            [
                ResultatEmpreinte("team_99.png", 0.7421, -6, (10, 20), (100, 100)),
                ResultatEmpreinte("team_18.png", 0.4110, 12, (0, 0), (100, 100)),
            ],
            seuil=0.60,
        )
        self.assertIn("`team_99.png`", table)
        self.assertIn("Coupable (> seuil)", table)
        self.assertIn("Écarté", table)


class TestServeurWebAPI(unittest.TestCase):
    def test_routes_api(self):
        from web import _traiter_api

        self.assertEqual(
            _traiter_api("/api/cesar", {"mode": "chiffrer", "message": "BONJOUR", "k": 3}),
            {"resultat": "ERQMRXU"},
        )
        self.assertEqual(
            _traiter_api("/api/rsa/cles", {"p": 5, "q": 11, "e": 3}),
            {"n": 55, "phi": 40, "d": 27},
        )
        chiffres_bsd = rsa_chiffrer_mot("BSD", 3, 55)
        self.assertEqual(
            _traiter_api(
                "/api/rsa/mot",
                {"mode": "casser", "chiffres": " ".join(map(str, chiffres_bsd)), "n": 55, "exposant": 3},
            )["mot"],
            "BSD",
        )
        self.assertEqual(
            _traiter_api("/api/sha256/texte", {"texte": "BSD"})["hash"],
            "49d9777da612e1f4e9269fa9f93ea324a66f9dcc7722ad812de124ef3f266d93",
        )


if __name__ == "__main__":
    unittest.main()

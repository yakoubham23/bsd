"""Serveur web local sans dépendance externe pour CryptoBox (stdlib http.server)."""

import base64
import hashlib
import json
import mimetypes
import sys
import warnings
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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
    rsa_chiffrer_mot,
    rsa_chiffrer_nombre,
    rsa_dechiffrer_mot,
    rsa_dechiffrer_nombre,
)
from cryptobox.sha256_utils import retrouver_mot_de_passe, sha256_texte
from cryptobox.vigenere import (
    casser_vigenere_longueur,
    estimer_longueur_cle,
    vigenere_chiffrer,
    vigenere_dechiffrer,
)

DOSSIER_UI = Path(__file__).resolve().parent / "web_ui"
MAX_CORPS_OCTETS = 8 * 1024 * 1024  # 8 Mio


def _parse_entiers(brut: str) -> list[int]:
    tokens = brut.replace(",", " ").split()
    if not tokens:
        raise ValueError("Saisissez au moins un nombre entier.")
    return [int(x) for x in tokens]


def _traiter_api(route: str, data: dict) -> dict:
    if route == "/api/cesar":
        mode = data.get("mode", "chiffrer")
        msg = str(data.get("message", ""))
        if mode == "brute":
            return {"resultats": [{"k": k, "texte": t} for k, t in cesar_force_brute(msg)]}
        k = int(data.get("k", 0))
        if mode == "chiffrer":
            return {"resultat": cesar_chiffrer(msg, k)}
        if mode == "dechiffrer":
            return {"resultat": cesar_dechiffrer(msg, k)}
        raise ValueError("Mode César inconnu.")

    if route == "/api/substitution":
        mode = data.get("mode", "chiffrer")
        if mode == "generer":
            return {"cle": generer_cle_substitution()}
        msg = str(data.get("message", ""))
        cle = str(data.get("cle", ""))
        if mode == "chiffrer":
            return {"resultat": substitution_chiffrer(msg, cle)}
        if mode == "dechiffrer":
            return {"resultat": substitution_dechiffrer(msg, cle)}
        raise ValueError("Mode substitution inconnu.")

    if route == "/api/transposition":
        mode = data.get("mode", "chiffrer")
        msg = str(data.get("message", ""))
        mot_cle = str(data.get("mot_cle", ""))
        if mode == "chiffrer":
            return {"resultat": transposition_chiffrer(msg, mot_cle)}
        if mode == "dechiffrer":
            return {"resultat": transposition_dechiffrer(msg, mot_cle)}
        raise ValueError("Mode transposition inconnu.")

    if route == "/api/vigenere":
        mode = data.get("mode", "chiffrer")
        msg = str(data.get("message", ""))
        if mode == "casser":
            longueur_brut = str(data.get("longueur", "")).strip()
            longueur = int(longueur_brut) if longueur_brut else estimer_longueur_cle(msg)
            cle, clair = casser_vigenere_longueur(msg, longueur)
            return {"longueur": longueur, "cle": cle, "resultat": clair}
        cle = str(data.get("cle", ""))
        if mode == "chiffrer":
            return {"resultat": vigenere_chiffrer(msg, cle)}
        if mode == "dechiffrer":
            return {"resultat": vigenere_dechiffrer(msg, cle)}
        raise ValueError("Mode Vigenère inconnu.")

    if route == "/api/rsa/cles":
        p = int(data["p"])
        q = int(data["q"])
        e = int(data["e"])
        n, phi, d = fabriquer_cles(p, q, e)
        return {"n": n, "phi": phi, "d": d}

    if route == "/api/rsa/nombre":
        mode = data.get("mode", "chiffrer")
        val = int(data["valeur"])
        exp = int(data["exposant"])
        n = int(data["n"])
        if mode == "chiffrer":
            return {"resultat": rsa_chiffrer_nombre(val, exp, n)}
        if mode == "dechiffrer":
            return {"resultat": rsa_dechiffrer_nombre(val, exp, n)}
        raise ValueError("Mode RSA nombre inconnu.")

    if route == "/api/rsa/mot":
        mode = data.get("mode", "chiffrer")
        n = int(data["n"])
        if mode == "chiffrer":
            e = int(data["exposant"])
            mot = str(data.get("texte", ""))
            nombres = rsa_chiffrer_mot(mot, e, n)
            return {"nombres": nombres, "texte": " ".join(str(x) for x in nombres)}
        if mode == "dechiffrer":
            d = int(data["exposant"])
            chiffres = _parse_entiers(str(data.get("chiffres", "")))
            return {"mot": rsa_dechiffrer_mot(chiffres, d, n)}
        if mode == "casser":
            e = int(data["exposant"])
            chiffres = _parse_entiers(str(data.get("chiffres", "")))
            p, q, phi, d, mot = casser_rsa_mot(chiffres, n, e)
            return {"p": p, "q": q, "phi": phi, "d": d, "mot": mot}
        raise ValueError("Mode RSA mot inconnu.")

    if route == "/api/sha256/texte":
        texte = str(data.get("texte", ""))
        return {"hash": sha256_texte(texte)}

    if route == "/api/sha256/fichiers":
        b1 = base64.b64decode(str(data.get("fichier1_b64", "")), validate=True)
        h1 = hashlib.sha256(b1).hexdigest()
        mode = data.get("mode", "hash")
        if mode == "hash":
            return {"hash1": h1}
        if mode == "comparer":
            b2 = base64.b64decode(str(data.get("fichier2_b64", "")), validate=True)
            h2 = hashlib.sha256(b2).hexdigest()
            return {"hash1": h1, "hash2": h2, "identiques": h1 == h2}
        raise ValueError("Mode SHA-256 fichier inconnu.")

    if route == "/api/sha256/bruteforce":
        empreinte = str(data.get("empreinte", ""))
        if len(empreinte.strip()) != 64:
            raise ValueError("L'empreinte SHA-256 doit contenir 64 caractères hexadécimaux.")
        mdp = retrouver_mot_de_passe(empreinte, longueur=4)
        return {"mot_de_passe": mdp}

    raise KeyError("Route API inconnue.")


class CryptoBoxHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _envoyer_json(self, status: int, payload: dict) -> None:
        corps = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(corps)))
        self.end_headers()
        self.wfile.write(corps)

    def do_GET(self) -> None:
        chemin = self.path.split("?", 1)[0]
        if chemin == "/":
            chemin = "/index.html"
        cible = (DOSSIER_UI / chemin.lstrip("/")).resolve()
        if not str(cible).startswith(str(DOSSIER_UI.resolve())) or not cible.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "Fichier introuvable")
            return

        mime, _ = mimetypes.guess_type(str(cible))
        contenu = cible.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(contenu)))
        self.end_headers()
        self.wfile.write(contenu)

    def do_POST(self) -> None:
        if not self.path.startswith("/api/"):
            self._envoyer_json(HTTPStatus.NOT_FOUND, {"erreur": "Route inconnue."})
            return

        longueur = int(self.headers.get("Content-Length", "0"))
        if longueur <= 0 or longueur > MAX_CORPS_OCTETS:
            self._envoyer_json(HTTPStatus.BAD_REQUEST, {"erreur": "Taille de requête invalide."})
            return

        try:
            corps = self.rfile.read(longueur).decode("utf-8")
            data = json.loads(corps)
            if not isinstance(data, dict):
                raise ValueError("Objet JSON attendu.")
            with warnings.catch_warnings(record=True) as avertissements:
                warnings.simplefilter("always", UserWarning)
                resultat = _traiter_api(self.path, data)
            if avertissements and isinstance(resultat, dict):
                resultat["avertissement"] = str(avertissements[0].message)
            self._envoyer_json(HTTPStatus.OK, resultat)
        except KeyError as err:
            self._envoyer_json(HTTPStatus.NOT_FOUND, {"erreur": str(err)})
        except (ValueError, TypeError, json.JSONDecodeError) as err:
            self._envoyer_json(HTTPStatus.BAD_REQUEST, {"erreur": str(err)})


def main() -> int:
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8051
    serveur = ThreadingHTTPServer(("127.0.0.1", port), CryptoBoxHandler)
    print(f"CryptoBox Web disponible sur http://127.0.0.1:{port}")
    try:
        serveur.serve_forever()
    except KeyboardInterrupt:
        print("\nArrêt du serveur.")
    finally:
        serveur.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

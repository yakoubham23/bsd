"""Brique 4 : Comparaison d'empreintes digitales (TP 4 · L'interro a fuité)."""

from __future__ import annotations

import argparse
from dataclasses import dataclass
from pathlib import Path

from cryptobox.vigenere import vigenere_dechiffrer

SEUIL_DEFAUT = 0.60


@dataclass(frozen=True)
class ResultatEmpreinte:
    fichier: str
    score: float
    angle: int
    top_left: tuple[int, int]
    taille_patch: tuple[int, int]


def _charger_cv2():
    try:
        import cv2
    except ImportError as err:
        raise RuntimeError(
            "OpenCV (opencv-python) est requis pour la brique 4 : pip install opencv-python"
        ) from err
    return cv2


def score_avec_localisation(trace, empreinte) -> tuple[float, int, tuple[int, int], tuple[int, int]]:
    """Calcule le meilleur score TM_CCOEFF_NORMED sur [-60, +60] deg (pas 3 deg) et sa position."""
    cv2 = _charger_cv2()
    t = cv2.resize(trace, None, fx=0.5, fy=0.5)
    e = cv2.resize(empreinte, None, fx=0.5, fy=0.5)
    h, w = t.shape

    meilleur = -1.0
    meilleur_angle = 0
    meilleur_loc = (0, 0)
    patch_h, patch_w = h // 2, w // 2

    for angle in range(-60, 61, 3):
        mat = cv2.getRotationMatrix2D((w / 2, h / 2), angle, 1.0)
        rot = cv2.warpAffine(t, mat, (w, h), borderMode=cv2.BORDER_REPLICATE)
        centre = rot[h // 4 : 3 * h // 4, w // 4 : 3 * w // 4]
        if centre.shape[0] > e.shape[0] or centre.shape[1] > e.shape[1]:
            continue
        res = cv2.matchTemplate(e, centre, cv2.TM_CCOEFF_NORMED)
        _, max_val, _, max_loc = cv2.minMaxLoc(res)
        if max_val > meilleur:
            meilleur = float(max_val)
            meilleur_angle = angle
            meilleur_loc = (int(max_loc[0] * 2), int(max_loc[1] * 2))
            patch_h, patch_w = centre.shape[0] * 2, centre.shape[1] * 2

    return meilleur, meilleur_angle, meilleur_loc, (patch_w, patch_h)


def score(trace, empreinte) -> float:
    """Version compatible avec la signature du sujet TP 4."""
    meilleur, _, _, _ = score_avec_localisation(trace, empreinte)
    return meilleur


def comparer_dossier(chemin_trace: str | Path, dossier_suspects: str | Path) -> list[ResultatEmpreinte]:
    """Compare une trace à tous les fichiers .png d'un dossier, triés par score décroissant."""
    cv2 = _charger_cv2()
    trace_path = Path(chemin_trace)
    trace = cv2.imread(str(trace_path), 0)
    if trace is None:
        raise FileNotFoundError(f"Impossible de lire la trace : {trace_path}")

    dossier = Path(dossier_suspects)
    fichiers = sorted(
        p for p in dossier.iterdir() if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".bmp"}
        and p.resolve() != trace_path.resolve()
    )
    if not fichiers:
        raise ValueError(f"Aucune image d'empreinte trouvée dans : {dossier}")

    resultats: list[ResultatEmpreinte] = []
    for f in fichiers:
        emp = cv2.imread(str(f), 0)
        if emp is None:
            continue
        s, angle, loc, taille = score_avec_localisation(trace, emp)
        resultats.append(
            ResultatEmpreinte(
                fichier=f.name,
                score=s,
                angle=angle,
                top_left=loc,
                taille_patch=taille,
            )
        )

    resultats.sort(key=lambda r: r.score, reverse=True)
    return resultats


def annoter_correspondance(
    chemin_empreinte: str | Path,
    resultat: ResultatEmpreinte,
    chemin_sortie: str | Path,
) -> Path:
    """Dessine un rectangle à l'endroit où la trace correspond sur l'empreinte du coupable."""
    cv2 = _charger_cv2()
    img = cv2.imread(str(chemin_empreinte), cv2.IMREAD_COLOR)
    if img is None:
        raise FileNotFoundError(f"Impossible de lire l'empreinte : {chemin_empreinte}")

    x, y = resultat.top_left
    w, h = resultat.taille_patch
    cv2.rectangle(img, (x, y), (x + w, y + h), (0, 0, 255), 3)

    etiquette = f"score={resultat.score:.4f} ({resultat.angle:+d} deg)"
    (tw, th), baseline = cv2.getTextSize(etiquette, cv2.FONT_HERSHEY_SIMPLEX, 0.55, 2)
    tx = max(4, min(x, img.shape[1] - tw - 12))
    ty = max(th + 10, y - 8)
    cv2.rectangle(img, (tx - 4, ty - th - 6), (tx + tw + 6, ty + baseline + 4), (0, 0, 255), -1)
    cv2.putText(
        img,
        etiquette,
        (tx, ty),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.55,
        (255, 255, 255),
        2,
    )
    sortie = Path(chemin_sortie)
    cv2.imwrite(str(sortie), img)
    return sortie


def formater_tableau_markdown(resultats: list[ResultatEmpreinte], seuil: float = SEUIL_DEFAUT) -> str:
    """Génère un tableau Markdown des scores pour le README."""
    lignes = [
        "| Fichier | Score | Angle | Verdict |",
        "| :--- | ---: | ---: | :--- |",
    ]
    for r in resultats:
        verdict = "Coupable (> seuil)" if r.score > seuil else "Écarté"
        lignes.append(f"| `{r.fichier}` | {r.score:.4f} | {r.angle:+d}° | {verdict} |")
    return "\n".join(lignes)


def main() -> int:
    parser = argparse.ArgumentParser(description="TP 4 : Comparaison d'empreintes et déchiffrement Vigenère")
    parser.add_argument("--trace", required=True, help="Chemin vers l'image trace de la clé USB")
    parser.add_argument("--dossier", required=True, help="Dossier contenant les empreintes des suspects")
    parser.add_argument("--cle", default="", help="Clé Vigenère du suspect retenu (optionnel)")
    parser.add_argument("--message", default="", help="Message chiffré à déchiffrer (optionnel)")
    parser.add_argument("--seuil", type=float, default=SEUIL_DEFAUT, help="Seuil de décision (défaut: 0.60)")
    parser.add_argument("--annoter", default="", help="Chemin PNG pour sauvegarder l'empreinte annotée")
    args = parser.parse_args()

    resultats = comparer_dossier(args.trace, args.dossier)
    print(formater_tableau_markdown(resultats, seuil=args.seuil))

    meilleur = resultats[0]
    if meilleur.score <= args.seuil:
        print(f"\nAucun score > {args.seuil:.2f} (max={meilleur.score:.4f}) -> INCONNU")
        return 0

    print(f"\nSuspect retenu : {meilleur.fichier} (score={meilleur.score:.4f}, angle={meilleur.angle:+d}°)")
    if args.annoter:
        annoter_correspondance(Path(args.dossier) / meilleur.fichier, meilleur, args.annoter)
        print(f"Image annotée enregistrée : {args.annoter}")
    if args.cle and args.message:
        print("Message déchiffré :", vigenere_dechiffrer(args.message, args.cle))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

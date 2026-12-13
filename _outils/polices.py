"""Les polices du site, servies par le site lui-même (13/12/2026).

Avant, chaque page chargeait ses polices chez Google Fonts, et Google voyait l'adresse IP de chaque visiteur. Ce script
les copie une fois dans /polices/ ; les pages les prennent là (le lien est posé dans chaque page par gabarit.py).

    python _outils/polices.py

Il lit les feuilles de Google (en woff2), garde seulement les alphabets du français et de l'anglais (latin et latin
étendu), télécharge chaque fichier et écrit :

  polices/polices.css   les polices de toutes les pages (Chakra Petch, Rajdhani, Teko)
  polices/skins.css     celles des neuf skins, seulement pour la page des skins
  polices/LICENCES.txt  la licence de chaque famille, avec sa mention de droits d'auteur

Toutes sont sous licence SIL Open Font License 1.1, qui permet de les héberger soi-même : le script le vérifie dans le
dépôt public des polices de Google (github.com/google/fonts, dossier « ofl ») et s'arrête si une famille n'y est pas.
Une police dont le navigateur n'a pas besoin n'est jamais téléchargée par le visiteur (c'est la règle des @font-face).
À relancer seulement pour ajouter une famille (un nouveau skin) : les fichiers ne changent pas d'eux-mêmes.
"""
import pathlib
import re
import urllib.request

RACINE = pathlib.Path(__file__).resolve().parent.parent
DOSSIER = RACINE / "polices"
ADRESSE = "/polices"
# Un navigateur récent : Google sert alors des woff2.
NAVIGATEUR = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"
ALPHABETS = {"latin", "latin-ext"}

FEUILLES = {
    "polices.css": ["Chakra Petch:wght@600;700", "Rajdhani:wght@500;600;700", "Teko:wght@500;600"],
    "skins.css": [
        "Jersey 10", "Silkscreen:wght@400;700", "Tiny5", "Saira Stencil One", "Barlow Condensed:wght@500;600",
        "Share Tech Mono", "Anton", "Pacifico", "Bebas Neue", "Barlow:wght@500;700", "Cinzel:wght@700",
        "Philosopher:wght@400;700", "Lilita One", "Nunito:wght@700;800", "Bangers", "Comic Neue:wght@400;700", "VT323",
    ],
}
TITRES = {
    "polices.css": "Les polices de toutes les pages",
    "skins.css": "Les polices des skins, pour la page des skins",
}


def lire(adresse: str) -> bytes:
    demande = urllib.request.Request(adresse, headers={"User-Agent": NAVIGATEUR})
    with urllib.request.urlopen(demande, timeout=30) as reponse:
        return reponse.read()


def nom_de_fichier(famille: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", famille.lower()).strip("-")


def licence(famille: str) -> str:
    """Le texte de la licence de la famille, pris dans le dépôt public des polices de Google (dossier « ofl »)."""
    dossier = re.sub(r"[^a-z0-9]", "", famille.lower())
    try:
        return lire(f"https://raw.githubusercontent.com/google/fonts/main/ofl/{dossier}/OFL.txt").decode("utf-8")
    except Exception as erreur:  # noqa: BLE001 — n'importe quel refus arrête tout
        raise SystemExit(f"{famille} : pas trouvée sous la licence SIL Open Font License ({erreur})") from erreur


def main() -> None:
    DOSSIER.mkdir(exist_ok=True)
    deja: dict[bytes, str] = {}  # une police « variable » sert le même fichier pour chaque graisse : un seul exemplaire
    familles: list[str] = []
    total = 0
    for nom_feuille, demandes in FEUILLES.items():
        requete = "&".join("family=" + d.replace(" ", "+") for d in demandes)
        feuille = lire(f"https://fonts.googleapis.com/css2?{requete}&display=swap").decode("utf-8")
        # Chaque bloc est précédé d'un commentaire qui nomme son alphabet : /* latin */ @font-face { ... }
        blocs = re.findall(r"/\* ([\w-]+) \*/\s*(@font-face \{.*?\})", feuille, re.S)
        css = [f"/* {TITRES[nom_feuille]} : copiées de Google Fonts le 13/12/2026 par _outils/polices.py, sous licence",
               "   SIL Open Font License 1.1 (voir LICENCES.txt). Seulement le latin et le latin étendu. */"]
        for alphabet, bloc in blocs:
            if alphabet not in ALPHABETS:
                continue
            famille = re.search(r"font-family: '([^']+)'", bloc).group(1)
            graisse = re.search(r"font-weight: (\d+)", bloc).group(1)
            source = re.search(r"url\((https://[^)]+\.woff2)\)", bloc).group(1)
            contenu = lire(source)
            if contenu not in deja:
                nom = f"{nom_de_fichier(famille)}-{graisse}-{alphabet}.woff2"
                deja[contenu] = nom
                (DOSSIER / nom).write_bytes(contenu)
                total += len(contenu)
            css.append(bloc.replace(source, f"{ADRESSE}/{deja[contenu]}"))
            if famille not in familles:
                familles.append(famille)
        (DOSSIER / nom_feuille).write_text("\n".join(css) + "\n", encoding="utf-8")
        print(f"{nom_feuille} : {len(css) - 2} styles")

    textes = ["Les polices de ce dossier sont sous licence SIL Open Font License 1.1.",
              "Voici, pour chaque famille, sa licence et sa mention de droits d'auteur.", ""]
    for famille in familles:
        textes += ["=" * 78, famille, "=" * 78, licence(famille).strip(), ""]
    (DOSSIER / "LICENCES.txt").write_text("\n".join(textes), encoding="utf-8")
    print(f"{len(deja)} fichiers, {total // 1024} Ko ; {len(familles)} familles, toutes sous SIL Open Font License")


if __name__ == "__main__":
    main()

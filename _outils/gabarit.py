"""Ce qui est pareil sur toutes les pages d'auroraapp.ca (12/12/2026, la refonte du site).

La barre de la famille en haut, la barre de l'application sur la page d'Aurora, d'Aurora Backup, d'Aurora Files, d'Aurora Display et
d'Aurora Equalizer, et le bas de page sont écrits une seule fois, ici. _outils/langues.py les pose dans chaque page française entre deux marques,
comme le bloc de référencement, puis fabrique la page anglaise avec le reste : ils ne peuvent plus diverger d'une page à
l'autre. Leur style est dans css/site.css, ce qui bouge (le menu du téléphone, la section en cours, le bouton « Remonter
en haut ») dans js/site.js. Les polices sont celles du site lui-même, dans /polices/ (_outils/polices.py) : plus aucune
page ne les demande à Google (13/12/2026).

Les textes sont écrits dans les deux langues (<span class="fr"> et <span class="en">), comme les pages. Les adresses
commencent par « / » : langues.py les mène aux pages anglaises (« /faq/ » devient « /en/faq/ »).
"""
import html
import pathlib
import re

RACINE = pathlib.Path(__file__).resolve().parent.parent

DEBUT_BARRE = "<!-- gabarit : barre du haut (fabriquée par _outils/langues.py, ne pas modifier ici) -->"
FIN_BARRE = "<!-- gabarit : fin de la barre du haut -->"
DEBUT_PIED = "<!-- gabarit : bas de page (fabriqué par _outils/langues.py, ne pas modifier ici) -->"
FIN_PIED = "<!-- gabarit : fin du bas de page -->"
STYLE = '<link rel="stylesheet" href="/css/site.css">'
CODE = '<script src="/js/site.js" defer></script>'
# Les polices, servies par le site : celles de toutes les pages, et celles des skins pour la page qui les montre.
POLICES = '<link rel="stylesheet" href="/polices/polices.css">'
POLICES_DES_SKINS = '<link rel="stylesheet" href="/polices/skins.css">'
# Les anciens liens vers Google Fonts (une page qui en aurait encore un le perd au prochain passage).
GOOGLE_FONTS = re.compile(
    r'[ \t]*<link rel="preconnect" href="https://fonts\.(?:googleapis|gstatic)\.com"(?: crossorigin)?>\r?\n'
    r'|[ \t]*<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?[^"]*">\r?\n'
)

# Les pages de la famille.
ADRESSES = {
    "aurora": "/aurora/",
    "backup": "/backup/",
    "files": "/files/",
    # Aurora Display (22/12/2026, sa page d'après la maquette approuvée).
    "display": "/display/",
    # Aurora Equalizer (30/12/2026, sa page d'après la maquette approuvée).
    "equalizer": "/equalizer/",
    # La page « Aurora pour les gamers » (20/12/2026, maquette approuvée) : en anglais à /en/gaming/ (langues.py).
    "jeux": "/jeux/",
    "skins": "/skins/",
    "aide": "/faq/",
}
KOFI = "https://ko-fi.com/auroraapp"
SUIVRE = [
    ("Discord", "https://discord.gg/fwftAMTeFK"),
    ("YouTube", "https://www.youtube.com/@Auroraapp-info"),
    ("Facebook", "https://www.facebook.com/AuroraMoniteur"),
    ("AlternativeTo", "https://alternativeto.net/software/aurora-hardware-monitor/about/"),
]

# Les cinq applications : leur logo, leur nom, leur rôle (court dans la barre, long dans le menu du téléphone), et ce
# qui permet de lire leur version dans leur page (la même ligne que leur fiche pour les moteurs de recherche).
APPLICATIONS = {
    "aurora": {
        "logo": "/favicon.svg",
        "court": "Aurora",
        "nom": "Aurora",
        "role": ("Moniteur de PC", "PC monitor"),
        "role_long": ("Moniteur de PC", "PC monitor"),
    },
    "backup": {
        "logo": "/img/backup/logo.svg",
        "court": "Backup",
        "nom": "Aurora Backup",
        "role": ("Sauvegarde", "File backup"),
        "role_long": ("Sauvegarde de tes fichiers", "Backs up your files"),
    },
    "files": {
        "logo": "/img/files/logo.svg",
        "court": "Files",
        "nom": "Aurora Files",
        "role": ("Explorateur", "File explorer"),
        "role_long": ("Explorateur de fichiers", "File explorer"),
    },
    "display": {
        "logo": "/img/display/logo.svg",
        "court": "Display",
        "nom": "Aurora Display",
        "role": ("Fonds et écrans", "Wallpapers"),
        "role_long": ("Fonds d'écran et écrans de boîtier", "Wallpapers and case screens"),
    },
    "equalizer": {
        "logo": "/img/equalizer/logo.svg",
        "court": "Equalizer",
        "nom": "Aurora Equalizer",
        "role": ("Le son", "Sound"),
        "role_long": ("Le son de ton PC", "Your PC's sound"),
    },
}

# Chaque page : l'endroit de la famille où elle est (souligné dans la barre), et, pour la page d'une application, les
# sections de sa barre (l'endroit de la page, le français, l'anglais). Une page à part d'une application (ses versions)
# reprend sa barre : « page » mène ses sections à la page de l'application, « courant » souligne la sienne, et
# « version_depuis » dit où lire le numéro de la version.
SECTIONS_D_AURORA = [
    ("#ce-qu-elle-fait", "Ce qu'elle fait", "What it does"),
    ("#accessoires", "Accessoires", "Add-ons"),
    ("#installer", "Installer", "Install"),
    ("#questions", "Questions", "Questions"),
    ("/aurora/versions/", "Versions", "Versions"),
]
SECTIONS_DE_BACKUP = [
    ("#ce-qu-elle-fait", "Ce qu'elle fait", "What it does"),
    ("#rien-n-est-efface", "Rien n'est effacé", "Nothing is deleted"),
    ("#installer", "Installer", "Install"),
    ("#questions", "Questions", "Questions"),
    ("/backup/versions/", "Versions", "Versions"),
]
SECTIONS_DE_FILES = [
    ("#ce-qu-il-fait", "Ce qu'il fait", "What it does"),
    ("#tes-fichiers-d-abord", "Tes fichiers d'abord", "Your files first"),
    ("#installer", "Installer", "Install"),
    ("#questions", "Questions", "Questions"),
    ("/files/versions/", "Versions", "Versions"),
]
SECTIONS_DE_DISPLAY = [
    ("#fonds", "Tes fonds d'écran", "Your wallpapers"),
    ("#boitier", "Ton boîtier", "Your case"),
    ("#ecrans-reconnus", "Écrans reconnus", "Supported screens"),
    ("#installer", "Installer", "Install"),
    ("#questions", "Questions", "Questions"),
    ("/display/versions/", "Versions", "Versions"),
]
SECTIONS_D_EQUALIZER = [
    ("#ecouter", "Écouter", "Listen"),
    ("#ce-que-tu-peux-faire", "Ce que tu peux faire", "What you can do"),
    ("#sans-crainte", "Sans crainte", "No worries"),
    ("#installer", "Installer", "Install"),
    ("#questions", "Questions", "Questions"),
    ("/equalizer/versions/", "Versions", "Versions"),
]
PAGES = {
    "index.html": {"ici": "accueil"},
    "aurora/index.html": {
        "ici": "aurora",
        "application": "aurora",
        "sections": SECTIONS_D_AURORA,
    },
    "aurora/versions/index.html": {
        "ici": "aurora",
        "application": "aurora",
        "sections": SECTIONS_D_AURORA,
        "page": "/aurora/",
        "courant": "/aurora/versions/",
        "version_depuis": "aurora/index.html",
    },
    "backup/index.html": {
        "ici": "backup",
        "application": "backup",
        "sections": SECTIONS_DE_BACKUP,
    },
    "backup/versions/index.html": {
        "ici": "backup",
        "application": "backup",
        "sections": SECTIONS_DE_BACKUP,
        "page": "/backup/",
        "courant": "/backup/versions/",
        "version_depuis": "backup/index.html",
    },
    "files/index.html": {
        "ici": "files",
        "application": "files",
        "sections": SECTIONS_DE_FILES,
    },
    "files/versions/index.html": {
        "ici": "files",
        "application": "files",
        "sections": SECTIONS_DE_FILES,
        "page": "/files/",
        "courant": "/files/versions/",
        "version_depuis": "files/index.html",
    },
    "display/index.html": {
        "ici": "display",
        "application": "display",
        "sections": SECTIONS_DE_DISPLAY,
    },
    "display/versions/index.html": {
        "ici": "display",
        "application": "display",
        "sections": SECTIONS_DE_DISPLAY,
        "page": "/display/",
        "courant": "/display/versions/",
        "version_depuis": "display/index.html",
    },
    "equalizer/index.html": {
        "ici": "equalizer",
        "application": "equalizer",
        "sections": SECTIONS_D_EQUALIZER,
    },
    "equalizer/versions/index.html": {
        "ici": "equalizer",
        "application": "equalizer",
        "sections": SECTIONS_D_EQUALIZER,
        "page": "/equalizer/",
        "courant": "/equalizer/versions/",
        "version_depuis": "equalizer/index.html",
    },
    "faq/index.html": {"ici": "aide"},
    "jeux/index.html": {"ici": "jeux"},
    "skins/index.html": {"ici": "skins", "polices_des_skins": True},
    "presse/index.html": {"ici": None},
    "conditions/index.html": {"ici": None},
    "licence/index.html": {"ici": "aurora"},
    "confidentialite/index.html": {"ici": None},
    "backup/licence/index.html": {"ici": "backup"},
    "files/licence/index.html": {"ici": "files"},
    "display/licence/index.html": {"ici": "display"},
    "equalizer/licence/index.html": {"ici": "equalizer"},
    # La page « introuvable » : GitHub Pages la montre pour toute adresse qui n'existe pas. Seulement son gabarit : ni
    # page anglaise (elle change de langue sur place), ni référencement, ni place dans sitemap.xml.
    "404.html": {"ici": None},
}

COEUR = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-7.5-4.7-9.6-9A5.4 5.4 0 0 1 12 6.3 5.4 5.4 0 0 1 '
         '21.6 12c-2.1 4.3-9.6 9-9.6 9z"/></svg>')
FLECHE = ('<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" '
          'stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="m7 10 5 5 5-5"/><path d="M4 21h16"/></svg>')
MENU = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>'


# La signature de son entreprise (13/12/2026, maquette approuvée) : seulement dans le bas de page, jamais dans la
# barre du haut. Tant que Norylis Technologies n'est pas immatriculée, les licences, les conditions et la
# confidentialité restent au nom de Denis.
DROITS = '<b class="site-droits">© 2026 Denis Desbiens · Norylis Technologies.</b> '


def deux(fr: str, en: str) -> str:
    """Un texte dans les deux langues ; tel quel s'il est le même."""
    if fr == en:
        return fr
    return f'<span class="fr">{fr}</span><span class="en">{en}</span>'


def version_de(page_fr: str, source: str) -> str:
    """La version d'une application, lue dans sa page : la première ligne « Version <b>…</b> », celle sous le bouton de
    téléchargement du haut (la même que lit sa fiche pour les moteurs de recherche, dans langues.py)."""
    trouvee = re.search(r"Version <b>([0-9.]+)</b>", page_fr)
    if not trouvee:
        raise ValueError(f"{source} : version de l'application introuvable")
    return trouvee.group(1)


def barre(reglage: dict, page_fr: str, source: str, fin: str) -> str:
    ici = reglage.get("ici")
    application = reglage.get("application")

    def courant(cle: str) -> str:
        return ' class="site-ici" aria-current="page"' if cle == ici else ""

    famille = []
    for cle, app in APPLICATIONS.items():
        famille.append(
            f'<a href="{ADRESSES[cle]}"{courant(cle)}><img src="{app["logo"]}" alt="" width="22" height="22">'
            f'<span class="site-nom"><b>{app["court"]}</b><small>{deux(*app["role"])}</small></span></a>')
    def simple(cle: str, texte: str) -> str:
        marque = ' site-ici" aria-current="page' if cle == ici else ""
        return f'<a class="site-simple{marque}" href="{ADRESSES[cle]}">{texte}</a>'

    simples = [simple("jeux", "Gamers"), simple("skins", "Skins"), simple("aide", deux("Aide", "Help"))]
    tiroir = []
    for cle, app in APPLICATIONS.items():
        tiroir.append(
            f'<a href="{ADRESSES[cle]}"{courant(cle)}><img src="{app["logo"]}" alt="" width="28" height="28">'
            f'<span>{app["nom"]}<small>{deux(*app["role_long"])}</small></span></a>')
    tiroir += [
        "<hr>",
        f'<a href="{ADRESSES["jeux"]}"{courant("jeux")}>{deux("Aurora pour les gamers", "Aurora for gamers")}</a>',
        f'<a href="{ADRESSES["skins"]}"{courant("skins")}>Skins</a>',
        f'<a href="{ADRESSES["aide"]}"{courant("aide")}>{deux("Aide et questions", "Help and FAQ")}</a>',
        f'<a href="{KOFI}" rel="noopener">{deux("♥ Offrir un café", "♥ Buy a coffee")}</a>',
    ]
    accueil = ' aria-current="page"' if ici == "accueil" else ""
    lignes = [
        f'<header class="site-barre{" site-part" if application else ""}">',
        '  <div class="site-cadre">',
        f'    <a class="site-marque" href="/" aria-label="Aurora, l\'accueil"{accueil}><img src="/favicon.svg" alt="" '
        'width="32" height="32"><span>AURORA</span></a>',
        f'    <nav class="site-famille" aria-label="Les applications">',
        *[f"      {lien}" for lien in famille],
        '      <span class="site-sep" aria-hidden="true"></span>',
        *[f"      {lien}" for lien in simples],
        "    </nav>",
        '    <div class="site-vide"></div>',
        f'    <a class="site-kofi" href="{KOFI}" rel="noopener" aria-label="Offrir un café">{COEUR}<span class="site-libelle">'
        f'{deux("Offrir un café", "Buy a coffee")}</span></a>',
        '    <div class="site-langues" role="group" aria-label="Langue / Language">',
        '      <button id="btn-fr" type="button" aria-pressed="true">FR</button>',
        '      <button id="btn-en" type="button" aria-pressed="false">EN</button>',
        "    </div>",
        f'    <button class="site-menu" type="button" aria-label="Menu" aria-expanded="false" aria-controls="site-tiroir">'
        f"{MENU}</button>",
        "  </div>",
        '  <nav class="site-tiroir" id="site-tiroir" aria-label="Menu">',
        *[f"    {lien}" for lien in tiroir],
        "  </nav>",
        "</header>",
    ]
    if application:
        app = APPLICATIONS[application]
        depuis = reglage.get("version_depuis")
        if depuis:
            version = version_de((RACINE / depuis).read_bytes().decode("utf-8"), depuis)
        else:
            version = version_de(page_fr, source)
        page = reglage.get("page", "")

        def section(ancre: str, fr: str, en: str) -> str:
            adresse = page + ancre if ancre.startswith("#") else ancre
            courant = ' class="site-ici" aria-current="page"' if ancre == reglage.get("courant") else ""
            return f'<a href="{adresse}"{courant}>{deux(fr, en)}</a>'

        sections = [section(*s) for s in reglage["sections"]]
        lignes += [
            '<div class="app-barre">',
            '  <div class="site-cadre">',
            f'    <a class="app-nom" href="{page or "#haut"}"><img src="{app["logo"]}" alt="" width="26" height="26">'
            f'{app["nom"]} <small>{html.escape(version)}</small></a>',
            f'    <nav aria-label="Sur cette page">',
            *[f"      {lien}" for lien in sections],
            "    </nav>",
            '    <div class="site-vide"></div>',
            f'    <a class="app-telecharger" href="{page}#installer" aria-label="Télécharger">{FLECHE}<span class="site-libelle">'
            f'{deux("Télécharger", "Download")}</span></a>',
            "  </div>",
            "</div>",
        ]
    return fin.join(lignes)


# Les étiquettes pour les lecteurs d'écran (un attribut ne peut pas avoir deux langues) : langues.py les traduit dans la
# page anglaise, avec les siennes (ETIQUETTES_EN).
ETIQUETTES = {
    "Aurora, l'accueil": "Aurora, home",
    "Les applications": "The apps",
    "Sur cette page": "On this page",
    "Offrir un café": "Buy a coffee",
    "Télécharger": "Download",
}


def pied(fin: str) -> str:
    def liste(titre: tuple[str, str], liens: list[str]) -> list[str]:
        return [
            "    <div>",
            f'      <p class="site-titre">{deux(*titre)}</p>',
            "      <ul>",
            *[f"        <li>{lien}</li>" for lien in liens],
            "      </ul>",
            "    </div>",
        ]

    applications = [
        f'<a href="{ADRESSES["aurora"]}">Aurora</a>',
        f'<a href="{ADRESSES["backup"]}">Aurora Backup</a>',
        f'<a href="{ADRESSES["files"]}">Aurora Files</a>',
        f'<a href="{ADRESSES["display"]}">Aurora Display</a>',
        f'<a href="{ADRESSES["equalizer"]}">Aurora Equalizer</a>',
        f'<a href="{ADRESSES["jeux"]}">{deux("Aurora pour les gamers", "Aurora for gamers")}</a>',
        f'<a href="{ADRESSES["skins"]}">{deux("Les skins", "The skins")}</a>',
        f'<a href="{ADRESSES["aurora"]}#stream-deck">{deux("Le module Stream Deck", "The Stream Deck plugin")}</a>',
    ]
    # Cinq applications ne tiennent pas sur une ligne : deux par deux, pour qu'aucun « · » ne traîne au bout.
    def deux_par_deux(liens: list[str]) -> str:
        return "<br>".join(" · ".join(liens[i:i + 2]) for i in range(0, len(liens), 2))

    versions = [f'<a href="{ADRESSES[cle]}versions/">{app["court"]}</a>' for cle, app in APPLICATIONS.items()]
    # La licence d'Aurora est à la racine du site : elle était là avant les autres.
    licences = [f'<a href="{"/" if cle == "aurora" else ADRESSES[cle]}licence/">{app["court"]}</a>' for cle, app in APPLICATIONS.items()]
    aide = [
        f'<a href="{ADRESSES["aide"]}">{deux("Questions fréquentes", "FAQ")}</a>',
        deux("Notes de version&nbsp;:", "Release notes:") + "<br>" + deux_par_deux(versions),
        f'<a href="mailto:contact@auroraapp.ca">{deux("Écrire à Denis", "Write to Denis")}</a>',
    ]
    a_propos = [
        f'<a href="/presse/">{deux("Trousse de presse", "Press kit")}</a>',
        "Licences&nbsp;:<br>" + deux_par_deux(licences),
        f'<a href="/conditions/">{deux("Conditions de vente", "Terms of sale")}</a>',
        f'<a href="/confidentialite/">{deux("Confidentialité", "Privacy")}</a>',
    ]
    suivre = [f'<a href="{adresse}" rel="noopener">{nom}</a>' for nom, adresse in SUIVRE]
    lignes = [
        '<footer class="site-pied">',
        '  <div class="site-cadre site-colonnes">',
        '    <div class="site-qui">',
        '      <a class="site-marque" href="/"><img src="/favicon.svg" alt="" width="32" height="32"><span>AURORA'
        '<small class="site-par">' + deux("par Norylis Technologies", "by Norylis Technologies") + '</small></span></a>',
        "      <p>" + deux(
            "Des logiciels gratuits pour Windows, en mots simples, sans compte ni publicité.",
            "Free software for Windows, in plain words, with no account and no ads.") + "</p>",
        f'      <a class="site-kofi" href="{KOFI}" rel="noopener">{COEUR}{deux("Offrir un café", "Buy a coffee")}</a>',
        "    </div>",
        *liste(("Les applications", "The apps"), applications),
        *liste(("Aide", "Help"), aide),
        *liste(("À propos", "About"), a_propos),
        *liste(("Suivre", "Follow"), suivre),
        "  </div>",
        '  <div class="site-cadre site-bas">',
        "    <span>" + deux(
            DROITS + "Des projets personnels, gratuits, offerts tels quels et sans garantie (voir leurs licences).",
            DROITS + "Personal projects, free, offered as is, with no warranty (see their licences).") + "</span>",
        "    <span>" + deux(
            "Ce site compte ses visiteurs avec Cloudflare, sans cookie et sans rien qui identifie personne&nbsp;; les "
            "applications, elles, n'en savent rien.",
            "This site counts its visitors with Cloudflare, with no cookies and nothing that identifies anyone; the apps "
            "themselves know nothing about it.") + "</span>",
        "  </div>",
        "</footer>",
    ]
    return fin.join(lignes)


# ——— L'accueil de la famille : ses cartes et « Quoi de neuf » se remplissent tout seuls ———
# Chaque carte lit sur la page de son application sa version, la taille de son installeur et le lien pour le
# télécharger ; « Quoi de neuf » lit la dernière version de chaque application sur sa page « Versions » (un simple
# correctif, <details class="version correctif">, laisse la place à la version d'avant). Une nouvelle version mise sur
# la page de son application et sur sa page « Versions » met donc aussi l'accueil à jour, au prochain passage de
# langues.py.
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre",
        "décembre"]
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
          "December"]

# Le même jour, la plus jeune application d'abord.
ORDRE_DU_JOUR = {"equalizer": 4, "display": 3, "files": 2, "backup": 1, "aurora": 0}


def date_lisible(iso: str) -> str:
    a, m, j = (int(x) for x in iso.split("-"))
    return (f'<time datetime="{iso}">'
            + deux(f"{'1er' if j == 1 else j} {MOIS[m - 1]} {a}", f"{MONTHS[m - 1]} {j}, {a}") + "</time>")


def lire_l_application(cle: str) -> dict:
    """Ce que la carte de l'accueil montre d'une application, lu sur sa page : sa version, sa taille, son lien."""
    source = ADRESSES[cle].strip("/") + "/index.html"
    page = (RACINE / source).read_bytes().decode("utf-8")
    meta = re.search(r"Version <b>([0-9.]+)</b> · ([0-9]+),([0-9]+)&nbsp;Mo · (signée?)\b", page)
    lien = re.search(r'href="(https://github\.com/Neurogis44/[^"]+/releases/download/[^"]+\.exe)"', page)
    if not (meta and lien):
        raise ValueError(f"{source} : version, taille ou lien de téléchargement introuvable pour l'accueil")
    version = meta.group(1)
    if version not in lien.group(1):
        raise ValueError(f"{source} : la version {version} ne correspond pas au lien {lien.group(1)}")
    return {"version": version, "taille": (meta.group(2), meta.group(3)), "signe": meta.group(4), "lien": lien.group(1)}


def telechargement(cle: str, fin: str) -> str:
    app = APPLICATIONS[cle]
    lu = lire_l_application(cle)
    entier, decimale = lu["taille"]
    lignes = [
        '<div class="pied-app">',
        # Trois cartes de large : « Découvrir » laisse sa place à « Télécharger » ; le nom reste pour les lecteurs d'écran.
        f'  <a class="bouton moyen" href="{ADRESSES[cle]}">{deux("Découvrir", "Discover")}<span class="site-cache"> {app["nom"]}</span></a>',
        f'  <a class="telecharger" href="{lu["lien"]}">{FLECHE}{deux("Télécharger", "Download")}</a>',
        "</div>",
        '<p class="ligne-meta">' + deux(
            f'Version <b>{lu["version"]}</b> · {entier},{decimale}&nbsp;Mo · {lu["signe"]}',
            f'Version <b>{lu["version"]}</b> · {entier}.{decimale}&nbsp;MB · signed') + "</p>",
    ]
    return fin.join(lignes)


def derniere_version(cle: str) -> dict:
    """La dernière version d'une application qui apporte quelque chose, lue sur sa page « Versions » : la première
    <details class="version"> (celles marquées « correctif » sont passées)."""
    adresse = ADRESSES[cle] + "versions/"
    source = adresse.strip("/") + "/index.html"
    page = (RACINE / source).read_bytes().decode("utf-8")
    m = re.search(r'<details class="version" id="([^"]+)"[^>]*>\s*<summary><span class="numero">([^<]+)</span>'
                  r'<time datetime="([0-9-]+)">.*?</time><h2 class="titre"><span class="fr">(.*?)</span>'
                  r'<span class="en">(.*?)</span>.*?<small><span class="fr">(.*?)</span><span class="en">(.*?)</span></small>',
                  page, re.S)
    if not m:
        raise ValueError(f"{source} : sa dernière version est illisible pour l'accueil")
    return {"numero": m.group(2), "date": m.group(3), "lien": f"{adresse}#{m.group(1)}",
            "titre": (m.group(4), m.group(5)), "resume": (m.group(6), m.group(7))}


def quoi_de_neuf(fin: str) -> str:
    entrees = sorted(((cle, derniere_version(cle)) for cle in APPLICATIONS),
                     key=lambda e: (e[1]["date"], ORDRE_DU_JOUR[e[0]]), reverse=True)
    lignes = ['<div class="journal">']
    for cle, v in entrees:
        app = APPLICATIONS[cle]
        titre = [t.rstrip(".") for t in v["titre"]]
        lignes.append(
            f'  <a class="entree" href="{v["lien"]}">{date_lisible(v["date"])}'
            f'<img src="{app["logo"]}" alt="" width="40" height="40"><span class="quoi"><small>{app["nom"]} {v["numero"]}</small>'
            f'<b>{deux(*titre)}</b><span>{deux(*v["resume"])}</span></span><span class="fleche" aria-hidden="true">›</span></a>')
    lignes.append("</div>")
    avec_versions = [cle for cle in APPLICATIONS if (RACINE / ADRESSES[cle].strip("/") / "versions" / "index.html").exists()]
    if len(avec_versions) == 1:
        nom = APPLICATIONS[avec_versions[0]]["nom"]
        lignes.append(f'<p class="apres-journal"><a class="lien-suite" href="{ADRESSES[avec_versions[0]]}versions/">'
                      f'{deux(f"Toutes les versions d'{nom} →", f"Every version of {nom} →")}</a></p>')
    elif avec_versions:
        liens = " · ".join(f'<a href="{ADRESSES[cle]}versions/">{APPLICATIONS[cle]["nom"]}</a>' for cle in avec_versions)
        lignes.append(f'<p class="apres-journal">{deux("Toutes les versions&nbsp;:", "Every version:")} {liens}</p>')
    return fin.join(lignes)


def marques(quoi: str) -> tuple[str, str]:
    return (f"<!-- gabarit : {quoi} (fabriqué par _outils/langues.py, ne pas modifier ici) -->",
            f"<!-- gabarit : fin de {quoi} -->")


def remplir_l_accueil(texte: str, source: str, fin: str) -> str:
    for cle in APPLICATIONS:
        debut, fin_marque = marques(f"la carte d'{APPLICATIONS[cle]['nom']}")
        texte = remplacer_entre(texte, debut, fin_marque, telechargement(cle, fin), source, fin)
    debut, fin_marque = marques("quoi de neuf")
    return remplacer_entre(texte, debut, fin_marque, quoi_de_neuf(fin), source, fin)


def remplacer_entre(texte: str, debut: str, fin_marque: str, contenu: str, source: str, fin: str) -> str:
    """Le contenu entre deux marques, en retrait comme la première (la barre et le bas de page sont au bord de la page ;
    les cartes de l'accueil, dans leur colonne)."""
    motif = r"([ \t]*)" + re.escape(debut) + r".*?" + re.escape(fin_marque)
    trouves = re.findall(motif, texte, re.S)
    if len(trouves) != 1:
        raise ValueError(f"{source} : les marques « {debut[:30]}… » trouvées {len(trouves)} fois (une seule attendue)")

    def poser_le_contenu(m: re.Match) -> str:
        retrait = m.group(1)
        lignes = [retrait + ligne if ligne else ligne for ligne in contenu.split(fin)]
        return retrait + debut + fin + fin.join(lignes) + fin + retrait + fin_marque

    return re.sub(motif, poser_le_contenu, texte, count=1, flags=re.S)


def poser(texte: str, source: str, fin: str) -> str:
    """La page française avec le gabarit à jour : le style et le code communs dans son <head>, sa barre du haut et son
    bas de page entre leurs marques."""
    reglage = PAGES.get(source)
    if reglage is None:
        raise ValueError(f"{source} : page absente de _outils/gabarit.py (PAGES)")
    if STYLE not in texte:
        if texte.count("<style>") != 1:
            raise ValueError(f"{source} : un seul <style> attendu, pour poser le style commun avant lui")
        texte = texte.replace("<style>", STYLE + fin + CODE + fin + "<style>")
    # Les polices du site, juste avant le style commun ; plus de Google Fonts.
    texte = GOOGLE_FONTS.sub("", texte)
    polices = [POLICES] + ([POLICES_DES_SKINS] if reglage.get("polices_des_skins") else [])
    for lien in polices:
        if lien not in texte:
            texte = texte.replace(STYLE, lien + fin + STYLE, 1)
    if "fonts.googleapis.com" in texte or "fonts.gstatic.com" in texte:
        raise ValueError(f"{source} : un lien vers Google Fonts que le gabarit ne sait pas retirer")
    texte = remplacer_entre(texte, DEBUT_BARRE, FIN_BARRE, barre(reglage, texte, source, fin), source, fin)
    texte = remplacer_entre(texte, DEBUT_PIED, FIN_PIED, pied(fin), source, fin)
    if source == "index.html":
        texte = remplir_l_accueil(texte, source, fin)
    return texte

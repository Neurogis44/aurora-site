"""Les pages anglaises du site (/en/…) et son référencement (05/10/2026).

Les pages du site sont écrites dans les deux langues (des <span class="fr"> et des <span class="en">) et servies à la
racine, en français. Ce script, à relancer après chaque modification d'une page (python _outils/langues.py) :

  0. pose dans chaque page française ce qui est pareil partout (12/12/2026) : la barre de la famille en haut, la barre
     de l'application sur la page de chaque application, et le bas de page, entre leurs marques
     « gabarit : … » (écrits dans _outils/gabarit.py, leur style dans css/site.css) ;
  1. met à jour, dans chaque page française, son titre, sa description, l'aperçu des partages et le bloc de
     référencement entre les marques « référencement : début / fin » : son adresse canonique, celle de l'autre langue
     (hreflang) et sa fiche pour les moteurs de recherche (données structurées : le logiciel, les questions de la FAQ) ;
  2. fabrique sa page anglaise sous /en/ : sans le texte français, en anglais d'emblée (images, vidéos et textes de
     remplacement anglais), ses liens vers les autres pages anglaises, ses images et fichiers pris à la racine ;
  3. écrit sitemap.xml (les deux langues de chaque page), robots.txt et la clé IndexNow.

Après chaque publication (le site en ligne, GitHub Pages fini) : python _outils/langues.py --annoncer
  annonce par IndexNow (Bing, Yandex, Seznam, Naver… ; pas Google, qui a sa Search Console) les pages qui ont changé
  depuis la dernière annonce — seulement celles déjà en ligne telles qu'elles sont dans le dépôt —, et retient leur
  empreinte dans _outils/indexnow-annonces.json pour ne jamais annoncer deux fois la même chose.

Les pages anglaises ne se modifient jamais à la main : elles sont refaites à chaque passage. Le dossier _outils n'est
pas publié (GitHub Pages passe le site par Jekyll, qui laisse de côté les dossiers qui commencent par « _ »).
"""
import datetime
import hashlib
import html
import json
import pathlib
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

import gabarit

SITE = "https://auroraapp.ca"
RACINE = pathlib.Path(__file__).resolve().parent.parent
# La clé IndexNow : publique par nature, elle est servie à la racine du site (`<clé>.txt`) pour prouver aux moteurs que
# les annonces viennent du site lui-même.
INDEXNOW_CLE = "743404afabe1bffc6ef75c519cc83979"
INDEXNOW_API = "https://api.indexnow.org/indexnow"
INDEXNOW_ETAT = RACINE / "_outils" / "indexnow-annonces.json"
DEBUT = "<!-- référencement : début (fabriqué par _outils/langues.py, ne pas modifier ici) -->"
FIN = "<!-- référencement : fin -->"
NOTE_FR = ("<!-- Page écrite dans les deux langues : sa version anglaise (/en/…) et son référencement se refont avec "
           "_outils/langues.py. -->")

# Chaque page : son fichier, son adresse, et ses textes pour les moteurs de recherche et les partages, dans les deux
# langues. Les descriptions françaises sont celles qu'avait le site ; les titres disent ce que les gens cherchent.
PAGES = [
    {
        "source": "index.html",
        "chemin": "/",
        "titre": ("Aurora — Moniteur de PC, sauvegarde et explorateur gratuits pour Windows",
                  "Aurora — Free PC Monitor, Backup and File Explorer for Windows"),
        "description": (
            "Cinq logiciels gratuits pour Windows : moniteur de PC, sauvegarde, explorateur de fichiers, fonds d'écran animés "
            "et égaliseur de son. Sans compte ni publicité.",
            "Five free programs for Windows: a PC monitor, file backup, a file explorer, animated wallpapers and a sound "
            "equalizer. No account, no ads.",
        ),
        "partage": ("Aurora — ton PC, en mots simples", "Aurora — your PC, in plain words"),
        "partage_description": (
            "Cinq logiciels gratuits pour Windows : Aurora surveille ton PC, Aurora Backup met tes fichiers à l'abri, "
            "Aurora Files te les met sous la main, Aurora Display habille tes écrans, Aurora Equalizer règle ton son. Sans "
            "compte ni publicité.",
            "Five free programs for Windows: Aurora watches your PC, Aurora Backup keeps your files safe, Aurora Files "
            "puts them at your fingertips, Aurora Display dresses up your screens, Aurora Equalizer shapes your sound. No "
            "account, no ads.",
        ),
    },
    {
        "source": "aurora/index.html",
        "chemin": "/aurora/",
        "titre": ("Aurora — Moniteur de PC gratuit pour Windows, en mots simples",
                  "Aurora — Free PC Monitor for Windows, in Plain Words"),
        "description": (
            "Aurora surveille ton PC et te dit en mots simples s'il va bien : températures, ventilateurs, disques, FPS, "
            "mises à jour de Windows. Gratuite, sans compte.",
            "Aurora watches your PC and tells you in plain words whether it's doing well: temperatures, fans, drives, FPS, "
            "Windows updates. Free, no account.",
        ),
        "partage": ("Aurora — ton PC, en clair", "Aurora — your PC, in plain sight"),
        "partage_description": (
            "Ton PC suivi en direct et jour après jour, expliqué en mots simples : sa santé, ce qui a changé, tes jeux, les "
            "mises à jour de Windows. Gratuite, sans compte, sans publicité.",
            "Your PC followed live and day after day, explained in plain words: its health, what changed, your games, "
            "Windows updates. Free, no account, no ads.",
        ),
    },
    {
        "source": "aurora/versions/index.html",
        "chemin": "/aurora/versions/",
        "titre": ("Les versions d'Aurora — notes de version du moniteur de PC",
                  "Aurora versions — release notes of the PC monitor"),
        "description": (
            "Chaque version d'Aurora, moniteur de PC gratuit pour Windows : ce qu'elle a apporté et quand, de la toute "
            "première à aujourd'hui.",
            "Every version of Aurora, the free PC monitor for Windows: what it brought and when, from the very first one "
            "to today.",
        ),
        "partage": ("Aurora — les versions", "Aurora — the versions"),
        "partage_description": (
            "Chaque version d'Aurora, ce qu'elle a apporté et quand. Ton Aurora te prévient elle-même quand une nouvelle "
            "version sort.",
            "Every version of Aurora, what it brought and when. Your Aurora tells you itself when a new version comes out.",
        ),
    },
    {
        "source": "faq/index.html",
        "chemin": "/faq/",
        "titre": ("Questions fréquentes — Aurora, Backup, Files, Display et Equalizer",
                  "FAQ — Aurora, Backup, Files, Display and Equalizer"),
        "description": (
            "Les réponses sur Aurora, Backup, Files, Display et Equalizer : installation, antivirus, capteurs, jeux, "
            "sauvegardes, fonds d'écran, son, vie privée, skins.",
            "Answers about Aurora, Backup, Files, Display and Equalizer: installation, antivirus, sensors, games, backups, "
            "wallpapers, sound, privacy, skins.",
        ),
        "partage": ("Aurora — l'aide", "Aurora — help"),
        "partage_description": (
            "Installation, antivirus, capteurs, jeux, sauvegardes, vie privée : les réponses courtes, en mots simples, "
            "pour les cinq applications.",
            "Installation, antivirus, sensors, games, backups, privacy: short answers, in plain words, for all five apps.",
        ),
    },
    {
        "source": "jeux/index.html",
        "chemin": "/jeux/",
        "titre": ("Aurora pour les gamers — tes FPS et tes saccades, expliqués",
                  "Aurora for gamers — your FPS and stutters, explained"),
        "description": (
            "FPS, 1 % bas, saccades : Aurora te dit ce qui plafonne tes images et ce qui s'est passé avant un plantage. "
            "Gratuite, pour Windows.",
            "FPS, 1% lows, stutters: Aurora tells you what caps your frames and what happened before a crash. Free, for "
            "Windows.",
        ),
        "partage": ("Aurora — tes FPS, expliqués", "Aurora — your FPS, explained"),
        "partage_description": (
            "Un compteur te dit combien. Aurora te dit pourquoi : ce qui plafonne tes images, d'où viennent les "
            "saccades, ce qui s'est passé avant un plantage. Gratuite, sans compte.",
            "A counter tells you how many. Aurora tells you why: what caps your frames, where stutters come from, what "
            "happened before a crash. Free, no account.",
        ),
    },
    {
        "source": "skins/index.html",
        "chemin": "/skins/",
        "titre": ("Skins pour Aurora — habille ton moniteur de PC", "Skins for Aurora — dress up your PC monitor"),
        "description": (
            "Des skins pour Aurora, le moniteur de PC gratuit : de nouvelles couleurs, polices et dessins, overlay de jeu "
            "compris. Neuf ambiances, 3 $ chacun.",
            "Skins for Aurora, the free PC monitor: new colours, fonts and drawings, game overlay included. Nine moods, "
            "CA$3 each.",
        ),
        "partage": ("Aurora — les skins", "Aurora — the skins"),
        "partage_description": (
            "Habille Aurora à ton goût : neuf skins, chacun avec son ambiance (blocs, tir tactique, ville ouverte, tir "
            "compétitif, arène de héros, bataille royale, BD de super-héros, salle des machines, vieil écran vert), pour "
            "tout Aurora, overlay de jeu compris. 3 $ chacun.",
            "Dress Aurora your way: nine skins, each with its own mood (blocks, tactical shooter, open city, competitive "
            "shooter, hero arena, battle royale, superhero comics, boiler room, old green screen), for all of Aurora, game "
            "overlay included. CA$3 each.",
        ),
    },
    {
        "source": "backup/index.html",
        "chemin": "/backup/",
        "titre": ("Aurora Backup — sauvegarde gratuite pour Windows, sans prise de tête",
                  "Aurora Backup — Free Backup for Windows, No Hassle"),
        "description": (
            "Aurora Backup copie tes fichiers sur un autre disque, toute seule, une fois par jour. Rien n'est "
            "écrasé, ni effacé sans ton accord. Gratuite, sans compte.",
            "Aurora Backup copies your files to another drive, on its own, once a day. Nothing is overwritten, or "
            "deleted without your consent. Free, no account.",
        ),
        "partage": ("Aurora Backup — tes fichiers, à l'abri", "Aurora Backup — your files, safe"),
        "partage_description": (
            "Une sauvegarde qui se fait oublier : tes fichiers copiés sur un autre disque, toute seule, une fois par jour, "
            "et rien n'est effacé sans ton accord. Gratuite, sans compte, sans publicité.",
            "A backup you can forget about: your files copied to another drive, on its own, once a day, and nothing is "
            "deleted without your consent. Free, no account, no ads.",
        ),
    },
    {
        "source": "backup/versions/index.html",
        "chemin": "/backup/versions/",
        "titre": ("Les versions d'Aurora Backup — notes de version", "Aurora Backup versions — release notes"),
        "description": (
            "Chaque version d'Aurora Backup, logiciel de sauvegarde gratuit pour Windows : ce qu'elle a apporté et quand, depuis la 1.0.",
            "Every version of Aurora Backup, the free backup program for Windows: what it brought and when, since 1.0.",
        ),
        "partage": ("Aurora Backup — les versions", "Aurora Backup — the versions"),
        "partage_description": (
            "Chaque version d'Aurora Backup, ce qu'elle a apporté et quand. Ton Aurora Backup te prévient elle-même quand une "
            "nouvelle version sort.",
            "Every version of Aurora Backup, what it brought and when. Your Aurora Backup tells you itself when a new version comes out.",
        ),
    },
    {
        "source": "backup/licence/index.html",
        "chemin": "/backup/licence/",
        "titre": ("Licence et vie privée — Aurora Backup", "Licence and privacy — Aurora Backup"),
        "description": (
            "La licence d'Aurora Backup, sauvegarde gratuite pour Windows, et tout ce qu'elle envoie et garde : en mots "
            "simples.",
            "The licence of Aurora Backup, the free backup app for Windows, and everything it sends and keeps: in plain "
            "words.",
        ),
        "partage": ("Aurora Backup — licence et vie privée", "Aurora Backup — licence and privacy"),
        "partage_description": (
            "Gratuite, et tes fichiers restent chez toi, sauf si tu choisis ton nuage : ce que tu peux faire d'Aurora Backup, "
            "et tout ce qu'elle envoie.",
            "Free, and your files stay with you, unless you choose your cloud: what you can do with Aurora Backup, and "
            "everything it sends.",
        ),
    },
    {
        "source": "files/index.html",
        "chemin": "/files/",
        "titre": ("Aurora Files — explorateur de fichiers gratuit pour Windows",
                  "Aurora Files — Free File Explorer for Windows"),
        "description": (
            "Aurora Files, explorateur de fichiers gratuit pour Windows : onglets, deux côtés, aperçu et recherche sur "
            "tout le PC. Tout s'annule. Sans compte.",
            "Aurora Files, a free file explorer for Windows: tabs, two sides, previews and search of the whole PC. "
            "Everything can be undone. No account.",
        ),
        "partage": ("Aurora Files — tes fichiers, sous la main", "Aurora Files — your files, right at hand"),
        "partage_description": (
            "Un explorateur de fichiers simple et beau : des onglets, deux côtés, l'aperçu de tes fichiers et la "
            "recherche sur tout le PC pendant que tu tapes. Gratuit, sans compte, sans publicité.",
            "A simple, good-looking file explorer: tabs, two sides, a preview of your files and a search of the whole "
            "PC as you type. Free, no account, no ads.",
        ),
    },
    {
        "source": "files/versions/index.html",
        "chemin": "/files/versions/",
        "titre": ("Les versions d'Aurora Files — notes de version", "Aurora Files versions — release notes"),
        "description": (
            "Chaque version d'Aurora Files, explorateur de fichiers gratuit pour Windows : ce qu'elle a apporté et quand, depuis la 1.0.",
            "Every version of Aurora Files, the free file explorer for Windows: what it brought and when, since 1.0.",
        ),
        "partage": ("Aurora Files — les versions", "Aurora Files — the versions"),
        "partage_description": (
            "Chaque version d'Aurora Files, ce qu'elle a apporté et quand. Ton Aurora Files te prévient lui-même quand une "
            "nouvelle version sort.",
            "Every version of Aurora Files, what it brought and when. Your Aurora Files tells you itself when a new version comes out.",
        ),
    },
    {
        "source": "files/licence/index.html",
        "chemin": "/files/licence/",
        "titre": ("Licence et vie privée — Aurora Files", "Licence and privacy — Aurora Files"),
        "description": (
            "La licence d'Aurora Files, explorateur de fichiers gratuit pour Windows, et tout ce qu'il envoie et garde : "
            "en mots simples.",
            "The licence of Aurora Files, the free file explorer for Windows, and everything it sends and keeps: in "
            "plain words.",
        ),
        "partage": ("Aurora Files — licence et vie privée", "Aurora Files — licence and privacy"),
        "partage_description": (
            "Gratuit, et tes fichiers restent chez toi : ce que tu peux faire d'Aurora Files, et la seule chose qu'il "
            "demande à Internet.",
            "Free, and your files stay with you: what you can do with Aurora Files, and the only thing it asks the "
            "Internet.",
        ),
    },
    {
        "source": "display/index.html",
        "chemin": "/display/",
        "titre": ("Aurora Display — fonds d'écran animés gratuits pour Windows",
                  "Aurora Display — Free Animated Wallpapers for Windows"),
        "description": (
            "Une photo, une vidéo, un GIF ou un diaporama derrière tes icônes, et le petit écran de ton boîtier. Gratuit pour "
            "Windows, sans compte.",
            "A photo, a video, a GIF or a slideshow behind your icons, and the little screen in your PC case. Free for Windows, "
            "no account.",
        ),
        "partage": ("Aurora Display — tous tes écrans, à ton goût", "Aurora Display — all your screens, your way"),
        "partage_description": (
            "Une photo, une vidéo, un GIF ou un diaporama derrière tes icônes, sur un moniteur ou étendu sur plusieurs. Et le "
            "petit écran ou le refroidisseur à chiffres de ton boîtier. Gratuit, sans compte.",
            "A photo, a video, a GIF or a slideshow behind your icons, on one monitor or spanned over several. And the little "
            "screen or the cooler with digits in your case. Free, no account.",
        ),
    },
    {
        "source": "display/versions/index.html",
        "chemin": "/display/versions/",
        "titre": ("Les versions d'Aurora Display — notes de version", "Aurora Display versions — release notes"),
        "description": (
            "Chaque version d'Aurora Display, les fonds d'écran animés gratuits pour Windows : ce qu'elle a apporté et quand, "
            "depuis la 1.0.",
            "Every version of Aurora Display, the free animated wallpapers for Windows: what it brought and when, since 1.0.",
        ),
        "partage": ("Aurora Display — les versions", "Aurora Display — the versions"),
        "partage_description": (
            "Chaque version d'Aurora Display, ce qu'elle a apporté et quand. Ton Aurora Display te prévient lui-même quand une "
            "nouvelle version sort.",
            "Every version of Aurora Display, what it brought and when. Your Aurora Display tells you itself when a new version "
            "comes out.",
        ),
    },
    {
        "source": "display/licence/index.html",
        "chemin": "/display/licence/",
        "titre": ("Licence et vie privée — Aurora Display", "Licence and privacy — Aurora Display"),
        "description": (
            "La licence d'Aurora Display, gratuit pour Windows, et tout ce qu'il envoie, garde et change : en mots simples.",
            "The licence of Aurora Display, free for Windows, and everything it sends, keeps and changes: in plain words.",
        ),
        "partage": ("Aurora Display — licence et vie privée", "Aurora Display — licence and privacy"),
        "partage_description": (
            "Gratuit, et tes images restent chez toi : ce que tu peux faire d'Aurora Display, et la seule chose qu'il demande à "
            "Internet.",
            "Free, and your pictures stay with you: what you can do with Aurora Display, and the only thing it asks the "
            "Internet.",
        ),
    },
    {
        "source": "equalizer/index.html",
        "chemin": "/equalizer/",
        "titre": ("Aurora Equalizer — égaliseur gratuit pour Windows, en un clic",
                  "Aurora Equalizer — Free Equalizer for Windows, in One Click"),
        "description": (
            "Égaliseur gratuit pour Windows : des ambiances toutes faites, un réglage par programme et la correction de ton "
            "casque. Sans compte, sans pilote.",
            "A free equalizer for Windows: ready-made moods, settings for each program and a correction for your headphones. "
            "No account, no driver.",
        ),
        "partage": ("Aurora Equalizer — un meilleur son, en un clic", "Aurora Equalizer — better sound, in one click"),
        "partage_description": (
            "Le son de tout ton PC, à ton goût : treize ambiances toutes faites, un réglage pour chaque programme, la "
            "correction de ton casque, et des pubs qui crient moins fort. Gratuit, sans compte, sans pilote.",
            "The sound of your whole PC, the way you like it: thirteen ready-made moods, settings for each program, a "
            "correction for your headphones, and ads that shout less. Free, no account, no driver.",
        ),
    },
    {
        "source": "equalizer/versions/index.html",
        "chemin": "/equalizer/versions/",
        "titre": ("Les versions d'Aurora Equalizer — notes de version", "Aurora Equalizer versions — release notes"),
        "description": (
            "Chaque version d'Aurora Equalizer, l'égaliseur gratuit pour Windows : ce qu'elle a apporté et quand, depuis la 1.0.",
            "Every version of Aurora Equalizer, the free equalizer for Windows: what it brought and when, since 1.0.",
        ),
        "partage": ("Aurora Equalizer — les versions", "Aurora Equalizer — the versions"),
        "partage_description": (
            "Chaque version d'Aurora Equalizer, ce qu'elle a apporté et quand. Ton Aurora Equalizer te prévient lui-même quand "
            "une nouvelle version sort.",
            "Every version of Aurora Equalizer, what it brought and when. Your Aurora Equalizer tells you itself when a new "
            "version comes out.",
        ),
    },
    {
        "source": "equalizer/licence/index.html",
        "chemin": "/equalizer/licence/",
        "titre": ("Licence et vie privée — Aurora Equalizer", "Licence and privacy — Aurora Equalizer"),
        "description": (
            "La licence d'Aurora Equalizer, gratuit pour Windows, et tout ce qu'il envoie, garde et change : en mots simples.",
            "The licence of Aurora Equalizer, free for Windows, and everything it sends, keeps and changes: in plain words.",
        ),
        "partage": ("Aurora Equalizer — licence et vie privée", "Aurora Equalizer — licence and privacy"),
        "partage_description": (
            "Gratuit, et ton son ne sort jamais de ton PC : ce que tu peux faire d'Aurora Equalizer, et la seule chose qu'il "
            "demande à Internet.",
            "Free, and your sound never leaves your PC: what you can do with Aurora Equalizer, and the only thing it asks the "
            "Internet.",
        ),
    },
    {
        "source": "presse/index.html",
        "chemin": "/presse/",
        "titre": ("Trousse de presse — Aurora, moniteur de PC gratuit", "Press kit — Aurora, the free PC monitor"),
        "description": (
            "Trousse de presse d'Aurora, moniteur matériel gratuit pour Windows : textes à copier, captures en haute "
            "résolution, logo et vidéos.",
            "The press kit of Aurora, the free hardware monitor for Windows: copy-ready text, high-resolution screenshots, "
            "logo and videos.",
        ),
        "partage": ("Aurora — trousse de presse", "Aurora — press kit"),
        "partage_description": (
            "Textes, captures, logo et vidéos pour parler d'Aurora, moniteur matériel gratuit pour Windows.",
            "Text, screenshots, logo and videos to cover Aurora, the free hardware monitor for Windows.",
        ),
    },
    {
        "source": "licence/index.html",
        "chemin": "/licence/",
        "titre": ("Licence — Aurora, moniteur de PC gratuit", "Licence — Aurora, the free PC monitor"),
        "description": (
            "La licence d'Aurora, moniteur matériel gratuit pour Windows : ce que tu peux en faire, en mots simples.",
            "The licence of Aurora, the free hardware monitor for Windows: what you can do with it, in plain words.",
        ),
        "partage": ("Aurora — licence", "Aurora — licence"),
        "partage_description": (
            "Aurora est gratuite : ce que tu peux en faire, en mots simples.",
            "Aurora is free: what you can do with it, in plain words.",
        ),
    },
    {
        "source": "conditions/index.html",
        "chemin": "/conditions/",
        "titre": ("Conditions de vente des skins — Aurora", "Skins terms of sale — Aurora"),
        "description": (
            "Conditions de vente et de remboursement des skins d'Aurora : ce que tu achètes, le paiement par Polar, la "
            "livraison, le remboursement.",
            "Terms of sale and refunds for Aurora skins: what you buy, payment through Polar, delivery, refunds.",
        ),
        "partage": ("Aurora — conditions de vente des skins", "Aurora — skins terms of sale"),
        "partage_description": (
            "Ce que tu achètes, le paiement, la livraison et le remboursement des skins d'Aurora, en mots simples.",
            "What you buy, payment, delivery and refunds for Aurora skins, in plain words.",
        ),
    },
    {
        "source": "confidentialite/index.html",
        "chemin": "/confidentialite/",
        "titre": ("Confidentialité — Aurora, moniteur de PC gratuit", "Privacy — Aurora, the free PC monitor"),
        "description": (
            "Ce qu'Aurora envoie sur Internet (trois choses seulement), ce qu'elle garde sur ton PC, et ce que fait le "
            "site : en mots simples.",
            "What Aurora sends to the Internet (three things only), what it keeps on your PC, and what the website "
            "does: in plain words.",
        ),
        "partage": ("Aurora — confidentialité", "Aurora — privacy"),
        "partage_description": (
            "Pas de compte, pas de publicité, pas de télémétrie : tout ce qu'Aurora envoie et garde, en mots simples.",
            "No account, no ads, no telemetry: everything Aurora sends and keeps, in plain words.",
        ),
    },
]

# Les étiquettes pour les lecteurs d'écran qui ne sont qu'en français ; les autres ont déjà leur anglais
# (« Fermer / Close ») ou leur attribut data-alt-en.
ETIQUETTES_EN = {
    "Thèmes": "Themes",
    "Onglets d'Aurora": "Aurora's tabs",
    "La radiographie animée": "The animated X-ray",
    "Le tableau de bord d'Aurora en mouvement": "Aurora's dashboard in motion",
    **gabarit.ETIQUETTES,
}

PROTEGE = re.compile(r"<(script|style)\b.*?</\1>", re.S | re.I)
JETON_SPAN = re.compile(r"<span\b[^>]*>|</span>", re.I)


def plages_protegees(texte: str) -> list[tuple[int, int]]:
    """Le code et les styles de la page : leur contenu n'est jamais touché (le code écrit lui-même ses deux langues)."""
    return [m.span() for m in PROTEGE.finditer(texte)]


def retirer_la_langue(texte: str, langue: str) -> str:
    """Le texte sans les <span class="langue">…</span>, sous-balises comprises (hors code et styles)."""
    protegees = plages_protegees(texte)
    pile: list[tuple[bool, int]] = []
    a_retirer: list[tuple[int, int]] = []
    for jeton in JETON_SPAN.finditer(texte):
        if any(debut <= jeton.start() < fin for debut, fin in protegees):
            continue
        if jeton.group(0).startswith("</"):
            if not pile:
                raise ValueError(f"</span> sans ouverture à {jeton.start()}")
            cible, debut = pile.pop()
            if cible:
                a_retirer.append((debut, jeton.end()))
        else:
            pile.append((jeton.group(0) == f'<span class="{langue}">', jeton.start()))
    if pile:
        raise ValueError(f"{len(pile)} <span> sans fermeture")
    retenues: list[tuple[int, int]] = []
    for debut, fin in sorted(a_retirer):
        if retenues and debut < retenues[-1][1]:
            continue
        retenues.append((debut, fin))
    for debut, fin in reversed(retenues):
        texte = texte[:debut] + texte[fin:]
    return texte


def en_clair(fragment: str) -> str:
    """Le texte d'un morceau de page, sans balises, espaces resserrées. Les balises de mise en forme (« <b>reputation</b>: »)
    disparaissent sans rien laisser, les autres (paragraphes, listes) laissent une espace entre leurs mots."""
    texte = re.sub(r"</?(?:a|b|i|em|strong|code|span|small|abbr|sup|sub|kbd)\b[^>]*>", "", fragment)
    texte = html.unescape(re.sub(r"<[^>]+>", " ", texte)).replace("\xa0", " ")
    return re.sub(r"\s+", " ", texte).strip()


def attribut(valeur: str) -> str:
    return valeur.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def remplacer_un(texte: str, motif: str, par: str, quoi: str) -> str:
    trouves = re.findall(motif, texte, re.S)
    if len(trouves) != 1:
        raise ValueError(f"{quoi} : trouvé {len(trouves)} fois")
    return re.sub(motif, lambda _: par, texte, count=1, flags=re.S)


# Les pages dont l'adresse anglaise a son propre nom (20/12/2026) : « /jeux/ » en français, « /en/gaming/ » en anglais,
# une adresse qu'on peut dire dans une vidéo. Les autres pages gardent le même chemin sous /en/. La page « introuvable »
# (404.html) fait la même chose dans son code.
CHEMINS_EN = {"/jeux/": "/gaming/"}


def chemin_anglais(chemin: str) -> str:
    """Le chemin d'une page française, vu de sa page anglaise (sans le « /en » du début)."""
    for francais, anglais in CHEMINS_EN.items():
        if chemin.startswith(francais):
            return anglais + chemin[len(francais):]
    return chemin


def fichier_anglais(source: str) -> str:
    """Le fichier de la page anglaise, sous en/ (« jeux/index.html » devient « en/gaming/index.html »)."""
    return "en" + chemin_anglais("/" + source)


def adresse(chemin: str, langue: str) -> str:
    return SITE + ("/en" + chemin_anglais(chemin) if langue == "en" else chemin)


def fiche_du_logiciel(page_fr: str, page: dict, langue: str) -> list[dict]:
    """La fiche d'Aurora pour sa page (/aurora/), lue dans la page : sa version, son installeur, sa taille."""
    version = re.search(r"Version <b>([0-9.]+)</b>", page_fr)
    installeur = re.search(r'href="(https://github\.com/Neurogis44/aurora-mises-a-jour/releases/[^"]*\.exe)"', page_fr)
    taille = re.search(r"([0-9]+),([0-9]+)&nbsp;Mo", page_fr)
    if not (version and installeur and taille):
        raise ValueError("page d'accueil : version, installeur ou taille introuvable")
    i = 0 if langue == "fr" else 1
    return [
        {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "Aurora",
            "alternateName": ["Aurora Moniteur Matériel", "Aurora Hardware Monitor"][i],
            "description": page["description"][i],
            "url": adresse(page["chemin"], langue),
            "inLanguage": langue,
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Windows 10, Windows 11",
            "softwareVersion": version.group(1),
            "fileSize": f"{taille.group(1)}.{taille.group(2)} MB",
            "downloadUrl": installeur.group(1),
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"},
            "author": {"@type": "Person", "name": "Denis"},
            "image": f"{SITE}/img/v1/partage.jpg",
            "screenshot": f"{SITE}/img/v1/vue-{langue}.webp",
        },
    ]


def fiche_du_site(langue: str) -> list[dict]:
    """La fiche du site lui-même, pour sa page d'accueil."""
    i = 0 if langue == "fr" else 1
    return [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "name": "Aurora",
            "alternateName": ["Aurora Moniteur Matériel", "Aurora Hardware Monitor"][i],
            "url": adresse("/", langue),
            "inLanguage": langue,
        },
    ]


def fiche_d_aurora_backup(page_fr: str, page: dict, langue: str) -> list[dict]:
    """La fiche d'Aurora Backup pour sa page (/backup/), lue dans la page : sa version, son installeur (publié dans le
    dépôt des installeurs d'Aurora, sous « backup-v… »), sa taille."""
    version = re.search(r"Version <b>([0-9.]+)</b>", page_fr)
    installeur = re.search(r'href="(https://github\.com/Neurogis44/aurora-mises-a-jour/releases/download/backup-v[^"]*\.exe)"', page_fr)
    taille = re.search(r"([0-9]+),([0-9]+)&nbsp;Mo", page_fr)
    if not (version and installeur and taille):
        raise ValueError("page d'Aurora Backup : version, installeur ou taille introuvable")
    i = 0 if langue == "fr" else 1
    return [
        {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "Aurora Backup",
            "description": page["description"][i],
            "url": adresse(page["chemin"], langue),
            "inLanguage": langue,
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Windows 10, Windows 11",
            "softwareVersion": version.group(1),
            "fileSize": f"{taille.group(1)}.{taille.group(2)} MB",
            "downloadUrl": installeur.group(1),
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"},
            "author": {"@type": "Person", "name": "Denis"},
            "image": f"{SITE}/img/backup/partage.jpg",
            "screenshot": f"{SITE}/img/backup/accueil-{langue}.webp",
        },
    ]


def fiche_d_aurora_files(page_fr: str, page: dict, langue: str) -> list[dict]:
    """La fiche d'Aurora Files pour sa page (/files/), lue dans la page : sa version, son installeur (publié dans son
    propre dépôt public des versions, celui que lit sa mise à jour en ligne), sa taille."""
    version = re.search(r"Version <b>([0-9.]+)</b>", page_fr)
    installeur = re.search(r'href="(https://github\.com/Neurogis44/aurora-files-versions/releases/download/v[^"]*\.exe)"', page_fr)
    taille = re.search(r"([0-9]+),([0-9]+)&nbsp;Mo", page_fr)
    if not (version and installeur and taille):
        raise ValueError("page d'Aurora Files : version, installeur ou taille introuvable")
    if f"/v{version.group(1)}/" not in installeur.group(1):
        raise ValueError(f"page d'Aurora Files : la version {version.group(1)} ne correspond pas à l'installeur")
    i = 0 if langue == "fr" else 1
    return [
        {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "Aurora Files",
            "description": page["description"][i],
            "url": adresse(page["chemin"], langue),
            "inLanguage": langue,
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Windows 10, Windows 11",
            "softwareVersion": version.group(1),
            "fileSize": f"{taille.group(1)}.{taille.group(2)} MB",
            "downloadUrl": installeur.group(1),
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"},
            "author": {"@type": "Person", "name": "Denis"},
            "image": f"{SITE}/img/files/partage.jpg",
            "screenshot": f"{SITE}/img/files/accueil-{langue}.webp",
        },
    ]


def fiche_d_aurora_display(page_fr: str, page: dict, langue: str) -> list[dict]:
    """La fiche d'Aurora Display pour sa page (/display/), lue dans la page : sa version, son installeur (publié dans son
    propre dépôt public des versions, celui que lit sa mise à jour en ligne), sa taille."""
    version = re.search(r"Version <b>([0-9.]+)</b>", page_fr)
    installeur = re.search(r'href="(https://github\.com/Neurogis44/aurora-display-versions/releases/download/v[^"]*\.exe)"', page_fr)
    taille = re.search(r"([0-9]+),([0-9]+)&nbsp;Mo", page_fr)
    if not (version and installeur and taille):
        raise ValueError("page d'Aurora Display : version, installeur ou taille introuvable")
    if f"/v{version.group(1)}/" not in installeur.group(1):
        raise ValueError(f"page d'Aurora Display : la version {version.group(1)} ne correspond pas à l'installeur")
    i = 0 if langue == "fr" else 1
    return [
        {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "Aurora Display",
            "description": page["description"][i],
            "url": adresse(page["chemin"], langue),
            "inLanguage": langue,
            "applicationCategory": "UtilitiesApplication",
            "operatingSystem": "Windows 10, Windows 11",
            "softwareVersion": version.group(1),
            "fileSize": f"{taille.group(1)}.{taille.group(2)} MB",
            "downloadUrl": installeur.group(1),
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"},
            "author": {"@type": "Person", "name": "Denis"},
            "image": f"{SITE}/img/display/partage.jpg",
            "screenshot": f"{SITE}/img/display/fonds-{langue}.webp",
        },
    ]


def fiche_d_aurora_equalizer(page_fr: str, page: dict, langue: str) -> list[dict]:
    """La fiche d'Aurora Equalizer pour sa page (/equalizer/), lue dans la page : sa version, son installeur (publié dans
    son propre dépôt public des versions, celui que lit sa mise à jour en ligne), sa taille. Windows 11 seulement : il n'a
    pas encore été essayé sous Windows 10, et sa page le dit."""
    version = re.search(r"Version <b>([0-9.]+)</b>", page_fr)
    installeur = re.search(r'href="(https://github\.com/Neurogis44/aurora-equalizer-versions/releases/download/v[^"]*\.exe)"', page_fr)
    taille = re.search(r"([0-9]+),([0-9]+)&nbsp;Mo", page_fr)
    if not (version and installeur and taille):
        raise ValueError("page d'Aurora Equalizer : version, installeur ou taille introuvable")
    if f"/v{version.group(1)}/" not in installeur.group(1):
        raise ValueError(f"page d'Aurora Equalizer : la version {version.group(1)} ne correspond pas à l'installeur")
    i = 0 if langue == "fr" else 1
    return [
        {
            "@context": "https://schema.org",
            "@type": "SoftwareApplication",
            "name": "Aurora Equalizer",
            "description": page["description"][i],
            "url": adresse(page["chemin"], langue),
            "inLanguage": langue,
            "applicationCategory": "MultimediaApplication",
            "operatingSystem": "Windows 11",
            "softwareVersion": version.group(1),
            "fileSize": f"{taille.group(1)}.{taille.group(2)} MB",
            "downloadUrl": installeur.group(1),
            "isAccessibleForFree": True,
            "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CAD"},
            "author": {"@type": "Person", "name": "Denis"},
            "image": f"{SITE}/img/equalizer/partage.jpg",
            "screenshot": f"{SITE}/img/equalizer/tiennes-{langue}.webp",
        },
    ]


def fiche_de_la_faq(page_fr: str, langue: str) -> list[dict]:
    """Les questions de la FAQ et leurs réponses, dans cette langue (chaque <details> : sa question, puis sa réponse)."""
    autre = "en" if langue == "fr" else "fr"
    questions = []
    for bloc in re.findall(r"<details\b[^>]*>(.*?)</details>", page_fr, re.S):
        sommaire = re.search(r"<summary>(.*?)</summary>", bloc, re.S)
        if not sommaire:
            continue
        question = en_clair(retirer_la_langue(sommaire.group(1), autre))
        reponse = en_clair(retirer_la_langue(bloc[sommaire.end():], autre))
        if question and reponse:
            questions.append({"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": reponse}})
    if len(questions) < 10:
        raise ValueError(f"FAQ : seulement {len(questions)} questions lues")
    return [{"@context": "https://schema.org", "@type": "FAQPage", "inLanguage": langue, "mainEntity": questions}]


def bloc_de_referencement(page: dict, page_fr: str, langue: str, fin: str) -> str:
    chemin = page["chemin"]
    lignes = [
        DEBUT,
        f'<link rel="canonical" href="{adresse(chemin, langue)}">',
        f'<link rel="alternate" hreflang="fr" href="{adresse(chemin, "fr")}">',
        f'<link rel="alternate" hreflang="en" href="{adresse(chemin, "en")}">',
        f'<link rel="alternate" hreflang="x-default" href="{adresse(chemin, "fr")}">',
        f'<meta property="og:url" content="{adresse(chemin, langue)}">',
        f'<meta property="og:site_name" content="Aurora">',
        f'<meta property="og:locale" content="{"fr_CA" if langue == "fr" else "en_US"}">',
        f'<meta property="og:locale:alternate" content="{"en_US" if langue == "fr" else "fr_CA"}">',
    ]
    fiches = []
    if chemin == "/":
        # L'accueil de la famille (depuis la refonte du 12/12/2026) : la fiche du site ; chaque application a la sienne
        # sur sa page.
        fiches = fiche_du_site(langue)
    elif chemin == "/aurora/":
        fiches = fiche_du_logiciel(page_fr, page, langue)
    elif chemin == "/faq/":
        fiches = fiche_de_la_faq(page_fr, langue)
    elif chemin == "/backup/":
        fiches = fiche_d_aurora_backup(page_fr, page, langue)
    elif chemin == "/files/":
        fiches = fiche_d_aurora_files(page_fr, page, langue)
    elif chemin == "/display/":
        fiches = fiche_d_aurora_display(page_fr, page, langue)
    elif chemin == "/equalizer/":
        fiches = fiche_d_aurora_equalizer(page_fr, page, langue)
    for fiche in fiches:
        donnees = json.dumps(fiche, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        lignes.append(f'<script type="application/ld+json">{donnees}</script>')
    lignes.append(FIN)
    return fin.join(lignes)


def entete(texte: str, page: dict, page_fr: str, langue: str, fin: str) -> str:
    """Titre, description, aperçu des partages et bloc de référencement de la page, dans cette langue."""
    i = 0 if langue == "fr" else 1
    texte = remplacer_un(texte, r"<title>.*?</title>", f"<title>{html.escape(page['titre'][i], quote=False)}</title>", "titre")
    texte = remplacer_un(texte, r'<meta name="description" content="[^"]*">',
                         f'<meta name="description" content="{attribut(page["description"][i])}">', "description")
    texte = remplacer_un(texte, r'<meta property="og:title" content="[^"]*">',
                         f'<meta property="og:title" content="{attribut(page["partage"][i])}">', "og:title")
    texte = remplacer_un(texte, r'<meta property="og:description" content="[^"]*">',
                         f'<meta property="og:description" content="{attribut(page["partage_description"][i])}">', "og:description")
    bloc = bloc_de_referencement(page, page_fr, langue, fin)
    if DEBUT in texte:
        texte = remplacer_un(texte, re.escape(DEBUT) + r".*?" + re.escape(FIN), bloc, "bloc de référencement")
    else:
        carte = '<meta name="twitter:card" content="summary_large_image">'
        texte = remplacer_un(texte, re.escape(carte), carte + fin + bloc, "twitter:card")
    # Le titre que le code remet à l'ouverture de la page.
    titres = f"var titres = {{ fr: {json.dumps(page['titre'][0], ensure_ascii=False)}, en: {json.dumps(page['titre'][1], ensure_ascii=False)} }};"
    return remplacer_un(texte, r"var titres = \{[^}]*\};", titres, "titres du code")


def lien_anglais(url: str, chemin_page: str) -> str:
    """Un lien de la page française, vu de sa page anglaise : vers la page anglaise si c'est une page du site (sans
    « ?lang= »), vers la racine si c'est une image ou un fichier ; les liens extérieurs et les ancres ne changent pas."""
    if not url or url.startswith(("#", "http:", "https:", "mailto:", "tel:", "data:", "javascript:", "//")):
        return url
    absolu = urllib.parse.urlsplit(urllib.parse.urljoin(SITE + chemin_page, url))
    chemin, requete = absolu.path, absolu.query
    if chemin.endswith("/") or chemin.endswith(".html"):
        chemin = "/en" + chemin_anglais(chemin)
        requete = "&".join(morceau for morceau in requete.split("&") if morceau and not morceau.startswith("lang="))
    return urllib.parse.urlunsplit(("", "", chemin, requete, absolu.fragment))


ATTRIBUT_URL = re.compile(r'(\s(?:href|src|poster|data-(?:src|poster|href)-(?:fr|en))=")([^"]*)(")')
BALISE_MEDIA = re.compile(r"<(?:img|video|source|a)\b[^>]*>", re.S)


def en_anglais_d_emblee(balise: str) -> str:
    """Une image, une vidéo ou un lien qui change selon la langue : sa version anglaise d'emblée."""
    def valeur(nom: str) -> str | None:
        trouve = re.search(r"\s" + nom + r'="([^"]*)"', balise)
        return trouve.group(1) if trouve else None

    def poser(nom: str, valeur_en: str) -> str:
        if re.search(r"\s" + nom + r'="[^"]*"', balise):
            return re.sub(r"(\s" + nom + r'=")[^"]*(")', lambda m: m.group(1) + valeur_en + m.group(2), balise, count=1)
        return balise[:-1] + f' {nom}="{valeur_en}">'

    for nom, donnee in (("src", "data-src-en"), ("poster", "data-poster-en"), ("href", "data-href-en")):
        valeur_en = valeur(donnee)
        if valeur_en is not None:
            balise = poser(nom, valeur_en)
    alt_en = valeur("data-alt-en")
    if alt_en is not None:
        balise = poser("aria-label" if balise.startswith("<video") else "alt", alt_en)
    return balise


def alt_en_francais(balise: str) -> str:
    """Une image dont le texte de remplacement change selon la langue : le français écrit d'emblée dans la page. Le code
    de la page ne le pose qu'à l'affichage, et les robots des moteurs de recherche ne voyaient qu'un texte vide (Bing en
    comptait 13 sur l'accueil)."""
    alt_fr = re.search(r'\sdata-alt-fr="([^"]*)"', balise)
    if not balise.startswith("<img") or alt_fr is None:
        return balise
    return re.sub(r'(\salt=)""', lambda m: f'{m.group(1)}"{alt_fr.group(1)}"', balise, count=1)


def hors_du_code(texte: str, fonction) -> str:
    """Applique `fonction` au texte de la page, sauf au code et aux styles."""
    morceaux, debut = [], 0
    for plage_debut, plage_fin in plages_protegees(texte):
        morceaux.append(fonction(texte[debut:plage_debut]))
        morceaux.append(texte[plage_debut:plage_fin])
        debut = plage_fin
    morceaux.append(fonction(texte[debut:]))
    return "".join(morceaux)


def page_anglaise(page_fr: str, page: dict, fin: str) -> str:
    texte = retirer_la_langue(page_fr, "fr")
    texte = remplacer_un(texte, r'<html lang="fr"[^>]*>', '<html lang="en" data-lang="en" data-langue-page="en">', "<html>")
    texte = texte.replace(fin + NOTE_FR, "")
    texte = remplacer_un(texte, r"<!doctype html>", "<!doctype html>" + fin + (
        f"<!-- Page anglaise fabriquée par _outils/langues.py à partir de {page['chemin']} (la page française, écrite dans "
        "les deux langues) : la modifier là, puis relancer le script. -->"), "doctype")
    texte = entete(texte, page, page_fr, "en", fin)

    def corps(morceau: str) -> str:
        morceau = BALISE_MEDIA.sub(lambda m: en_anglais_d_emblee(m.group(0)), morceau)
        morceau = ATTRIBUT_URL.sub(lambda m: m.group(1) + lien_anglais(m.group(2), page["chemin"]) + m.group(3), morceau)
        for francais, anglais in ETIQUETTES_EN.items():
            morceau = morceau.replace(f'aria-label="{francais}"', f'aria-label="{anglais}"')
        return morceau

    return hors_du_code(texte, corps)


A_POSER = re.compile(r"\[\[[A-Z-]+\]\]")


def restes_a_poser() -> list[str]:
    """Les pages préparées avant une sortie, où il manque encore quelque chose (« [[EMPREINTE]] »…) : à ne pas mettre en
    ligne telles quelles."""
    return [page["source"] for page in PAGES if A_POSER.search((RACINE / page["source"]).read_bytes().decode("utf-8"))]


def ecrire_si_change(chemin: pathlib.Path, texte: str) -> bool:
    octets = texte.encode("utf-8")
    if chemin.exists() and chemin.read_bytes() == octets:
        return False
    chemin.parent.mkdir(parents=True, exist_ok=True)
    chemin.write_bytes(octets)
    return True


def main() -> None:
    # Bing veut une description de 25 à 160 caractères (ses outils pour les webmestres le reprochaient à trois pages).
    for page in PAGES:
        for description in page["description"]:
            if not 25 <= len(description) <= 160:
                raise ValueError(f"{page['chemin']} : description de {len(description)} caractères (de 25 à 160)")
    plan = []
    for page in PAGES:
        source = RACINE / page["source"]
        texte = source.read_bytes().decode("utf-8")
        fin = "\r\n" if "\r\n" in texte else "\n"
        if NOTE_FR not in texte:
            texte = remplacer_un(texte, r"<!doctype html>", "<!doctype html>" + fin + NOTE_FR, "doctype")
        texte = gabarit.poser(texte, page["source"], fin)
        texte = hors_du_code(texte, lambda morceau: BALISE_MEDIA.sub(lambda m: alt_en_francais(m.group(0)), morceau))
        francaise = entete(texte, page, texte, "fr", fin)
        anglaise = page_anglaise(francaise, page, fin)
        cible = RACINE / fichier_anglais(page["source"])
        for chemin, contenu in ((source, francaise), (cible, anglaise)):
            print(f"{chemin.relative_to(RACINE)} : {'écrite' if ecrire_si_change(chemin, contenu) else 'inchangée'}")
        jour = datetime.date.fromtimestamp(source.stat().st_mtime).isoformat()
        plan.append((page["chemin"], jour))

    # La page « introuvable » (404.html, 13/12/2026) : seulement son gabarit, la barre, le bas de page et les polices.
    # Elle change de langue sur place (une seule page pour /… et /en/…) et n'a rien à faire dans sitemap.xml.
    introuvable = RACINE / "404.html"
    texte = introuvable.read_bytes().decode("utf-8")
    fin = "\r\n" if "\r\n" in texte else "\n"
    texte = gabarit.poser(texte, "404.html", fin)
    print(f"404.html : {'écrite' if ecrire_si_change(introuvable, texte) else 'inchangée'}")

    lignes = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for chemin, jour in plan:
        for langue in ("fr", "en"):
            lignes += [
                "  <url>",
                f"    <loc>{adresse(chemin, langue)}</loc>",
                f"    <lastmod>{jour}</lastmod>",
                f'    <xhtml:link rel="alternate" hreflang="fr" href="{adresse(chemin, "fr")}"/>',
                f'    <xhtml:link rel="alternate" hreflang="en" href="{adresse(chemin, "en")}"/>',
                f'    <xhtml:link rel="alternate" hreflang="x-default" href="{adresse(chemin, "fr")}"/>',
                "  </url>",
            ]
    lignes.append("</urlset>")
    for nom, contenu in (("sitemap.xml", "\r\n".join(lignes) + "\r\n"),
                         ("robots.txt", f"User-agent: *\r\nAllow: /\r\n\r\nSitemap: {SITE}/sitemap.xml\r\n"),
                         (f"{INDEXNOW_CLE}.txt", INDEXNOW_CLE)):
        print(f"{nom} : {'écrit' if ecrire_si_change(RACINE / nom, contenu) else 'inchangé'}")
    if restes := restes_a_poser():
        print(f"ATTENTION, à ne pas mettre en ligne : une marque « [[…]] » reste à poser dans {', '.join(restes)}")


# Ce que veulent dire les refus d'IndexNow (sa documentation, indexnow.org).
REFUS_INDEXNOW = {
    400: "requête mal formée",
    403: "clé refusée : son fichier est-il en ligne ?",
    422: "adresses hors du site, ou clé qui ne correspond pas",
    429: "trop d'annonces d'un coup : réessayer plus tard",
}


def lire_en_ligne(url: str) -> bytes:
    """Le fichier tel que le site le sert en ce moment (un paramètre en plus pour passer à travers les caches)."""
    try:
        with urllib.request.urlopen(f"{url}?v={int(time.time())}", timeout=30) as reponse:
            return reponse.read()
    except urllib.error.URLError as erreur:
        raise ValueError(f"{url} : illisible en ligne ({erreur})")


def annoncer() -> None:
    """Après une publication : les pages qui ont changé depuis la dernière annonce, annoncées par IndexNow. Seulement
    celles déjà en ligne telles qu'elles sont dans le dépôt (sinon le moteur lirait l'ancienne)."""
    if restes := restes_a_poser():
        raise ValueError(f"une marque « [[…]] » reste à poser dans {', '.join(restes)}")
    try:
        cle_en_ligne = lire_en_ligne(f"{SITE}/{INDEXNOW_CLE}.txt").decode("utf-8").strip()
    except ValueError:
        cle_en_ligne = None
    if cle_en_ligne != INDEXNOW_CLE:
        raise ValueError("la clé IndexNow n'est pas encore en ligne : publier d'abord, puis annoncer")
    etat = json.loads(INDEXNOW_ETAT.read_text(encoding="utf-8")) if INDEXNOW_ETAT.exists() else {}
    nouvelles: dict[str, str] = {}
    for page in PAGES:
        for langue in ("fr", "en"):
            url = adresse(page["chemin"], langue)
            fichier = fichier_anglais(page["source"]) if langue == "en" else page["source"]
            depot = subprocess.run(["git", "show", f"HEAD:{fichier}"], cwd=RACINE, capture_output=True, check=True).stdout
            if lire_en_ligne(url) != depot:
                print(f"{url} : pas encore en ligne telle qu'au dépôt, pas annoncée")
                continue
            empreinte = hashlib.sha256(depot).hexdigest()
            if etat.get(url) != empreinte:
                nouvelles[url] = empreinte
    if not nouvelles:
        print("IndexNow : rien de nouveau à annoncer")
        return
    corps = {
        "host": urllib.parse.urlsplit(SITE).hostname,
        "key": INDEXNOW_CLE,
        "keyLocation": f"{SITE}/{INDEXNOW_CLE}.txt",
        "urlList": list(nouvelles),
    }
    requete = urllib.request.Request(
        INDEXNOW_API,
        data=json.dumps(corps).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8", "User-Agent": "auroraapp.ca (contact@auroraapp.ca)"},
    )
    try:
        with urllib.request.urlopen(requete, timeout=30) as reponse:
            statut = reponse.status
    except urllib.error.HTTPError as erreur:
        raise ValueError(f"IndexNow a refusé l'annonce : {erreur.code}, {REFUS_INDEXNOW.get(erreur.code, erreur.reason)}")
    # 200 : reçue ; 202 : reçue, la clé sera vérifiée (la première fois).
    etat.update(nouvelles)
    INDEXNOW_ETAT.write_text(json.dumps(etat, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"IndexNow : {len(nouvelles)} page(s) annoncée(s), réponse {statut} :")
    for url in nouvelles:
        print(f"  {url}")


if __name__ == "__main__":
    try:
        annoncer() if "--annoncer" in sys.argv else main()
    except ValueError as erreur:
        sys.exit(f"rien n'est fini : {erreur}")

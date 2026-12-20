# Outils du site (non publiés)

Le dossier `_outils` n'est pas publié : GitHub Pages passe le site par Jekyll, qui laisse de côté les dossiers dont le
nom commence par « _ ».

## `langues.py` : les pages anglaises et le référencement

Les pages du site (`index.html`, `faq/`, `skins/`, `backup/`, `presse/`, `licence/`, `conditions/`, `confidentialite/`) sont écrites dans les deux
langues et servies à la racine, en français. **Après chaque modification d'une page**, relancer :

```
python _outils/langues.py
```

Il refait :

- dans chaque page française : son titre, sa description, l'aperçu des partages et le bloc entre les marques
  « référencement : début / fin » (adresse canonique, adresse de l'autre langue, fiche pour les moteurs de recherche :
  le logiciel avec sa version et son installeur lus dans la page, les questions de la FAQ) ;
- sa page anglaise sous `en/` (sans le texte français, en anglais d'emblée, liens vers les pages anglaises) ;
- `sitemap.xml` et `robots.txt`.

**Après chaque publication** (le site en ligne, GitHub Pages fini), annoncer les pages qui ont changé par IndexNow
(Bing, Yandex, Seznam, Naver… ; Google a sa Search Console) :

```
python _outils/langues.py --annoncer
```

Seulement les pages déjà en ligne telles qu'elles sont dans le dépôt, et seulement celles qui ont changé depuis la
dernière annonce (leurs empreintes sont gardées dans `_outils/indexnow-annonces.json`, à enregistrer dans le dépôt). La
clé IndexNow est le fichier `743404afabe1bffc6ef75c519cc83979.txt` à la racine : publique par nature, ne pas l'effacer.

Une page anglaise garde le même chemin sous `en/`, sauf celles de `CHEMINS_EN` (en haut du script) : la page
« Aurora pour les gamers », `/jeux/`, est `/en/gaming/` en anglais (20/12/2026). `404.html` fait la même chose dans son
code.

**Ne jamais modifier une page de `en/` à la main** : elle est refaite à chaque passage. Les titres et descriptions des
deux langues sont dans `PAGES`, en haut du script. Une nouvelle page du site s'y ajoute aussi.

Chaque langue a sa propre adresse : la page reste dans sa langue (jamais d'après celle du navigateur : les robots des
moteurs de recherche lisent en anglais), les boutons FR et EN mènent à l'autre adresse, un lien « ?lang=en » ou un
choix déjà fait aussi, et une pastille propose l'autre version à un navigateur dans l'autre langue.

La page « introuvable » (`404.html`, à la racine) fait exception : GitHub Pages la montre pour toute adresse qui
n'existe pas, française ou anglaise. `langues.py` y pose seulement le gabarit (barre, bas de page, polices) ; elle change
de langue sur place, n'a pas de page anglaise et n'entre pas dans `sitemap.xml`. Ses liens commencent tous par « / ».

## `polices.py` : les polices du site

Les polices (Chakra Petch, Rajdhani, Teko, et celles des skins pour la page des skins) sont servies par le site
lui-même, dans `polices/`, depuis le 13/12/2026 : plus aucune page ne les demande à Google. `gabarit.py` pose leur lien
dans chaque page et retire tout lien vers Google Fonts. À relancer seulement pour ajouter une famille (un nouveau skin :
l'ajouter dans `FEUILLES`, en haut du script) :

```
python _outils/polices.py
```

Il garde seulement les alphabets du français et de l'anglais, vérifie que chaque famille est sous licence SIL Open Font
License et écrit leurs licences dans `polices/LICENCES.txt`.

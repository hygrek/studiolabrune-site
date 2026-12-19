# studio.La Brune — site studiolabrune.com

- Contenus modifiables : `content/projets/*.json` (un fichier par projet) et `content/accueil.json`.
- Photos : dossier `media/` (JPG, PNG ou WebP, n'importe quelle taille : le site les optimise).
- Administration sans code : https://app.pagescms.org (connexion GitHub), configurée par `.pages.yml`.
- Build : `pip install -r requirements.txt && python build.py` → site statique dans `dist/` (Netlify le lance à chaque modification).

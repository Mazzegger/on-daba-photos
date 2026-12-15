# on-daba-photos

Génération des photos du livre de cuisine « On daba quoi aujourd'hui ? » avec FLUX.1 [schnell] (Black Forest Labs, licence Apache 2.0) et stable-diffusion.cpp, sur les serveurs gratuits de GitHub Actions.

- `prompts.json` : la description de chaque plat
- `setup.py` : téléchargement du modèle
- `gen.py` : génération d'une partie des images
- `.github/workflows/gen.yml` : lancement en parallèle (Actions > generate-photos > Run workflow)

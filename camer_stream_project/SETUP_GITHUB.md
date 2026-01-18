# 🚀 Instructions pour publier CamerStream sur GitHub

## Méthode 1: Via l'interface web GitHub

1. **Télécharger le projet** : Téléchargez le fichier `camer_stream_project.zip`

2. **Créer un nouveau dépôt sur GitHub** :
   - Allez sur https://github.com/new
   - Nom du dépôt : `camer_stream`
   - Description : `🎬 Plateforme de streaming de films et musiques camerounais avec système de recommandation hybride`
   - Cochez "Public"
   - NE PAS initialiser avec README (on en a déjà un)
   - Cliquez "Create repository"

3. **Uploader via GitHub** :
   - Cliquez "uploading an existing file"
   - Glissez-déposez tous les fichiers extraits du zip
   - Commit message : `🎬 Initial commit - CamerStream`

---

## Méthode 2: Via Git en ligne de commande (recommandé)

### Prérequis
- Git installé sur votre machine
- Compte GitHub configuré

### Étapes

```bash
# 1. Extraire le projet
unzip camer_stream_project.zip -d camer_stream
cd camer_stream

# 2. Initialiser Git (si pas déjà fait)
git init
git branch -M main

# 3. Configurer votre identité Git
git config user.email "votre@email.com"
git config user.name "Votre Nom"

# 4. Ajouter tous les fichiers
git add .
git commit -m "🎬 Initial commit - CamerStream"

# 5. Créer le dépôt sur GitHub (via CLI ou interface web)
# Option A: Avec GitHub CLI
gh repo create camer_stream --public --description "🎬 Plateforme de streaming camerounaise"

# Option B: Créez manuellement sur github.com/new

# 6. Connecter et pousser
git remote add origin https://github.com/VOTRE_USERNAME/camer_stream.git
git push -u origin main
```

---

## Méthode 3: GitHub Desktop

1. Téléchargez GitHub Desktop : https://desktop.github.com/
2. Extrayez le zip
3. File → Add Local Repository → Sélectionnez le dossier
4. Publish repository
5. Décochez "Keep this code private"
6. Publish!

---

## 🎉 Après publication

Votre dépôt sera disponible à :
```
https://github.com/VOTRE_USERNAME/camer_stream
```

### Structure finale sur GitHub :

```
camer_stream/
├── 📄 README.md          (page d'accueil du projet)
├── 📄 LICENSE            (licence MIT)
├── 📄 requirements.txt   (dépendances Python)
├── 📄 config.py          (configuration)
├── 📄 run.py             (point d'entrée)
├── 📄 seed_database.py   (initialisation BDD)
├── 📁 app/               (application Flask)
│   ├── recommender/      (3 algorithmes)
│   ├── templates/        (pages HTML)
│   └── static/           (CSS, JS)
├── 📁 data/              (génération données)
├── 📁 tests/             (tests pytest)
└── 📁 docs/              (documentation)
```

---

## ✅ Vérification

Après publication, vérifiez que :
- [ ] Le README s'affiche correctement avec les badges
- [ ] La licence est bien MIT
- [ ] Les 37 fichiers sont présents
- [ ] La description du projet est visible

Bon push ! 🚀

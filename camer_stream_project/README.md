# 🎬 CamerStream

<div align="center">

![CamerStream Logo](docs/logo.png)

**Plateforme de Streaming de Films et Musiques Camerounais avec Système de Recommandation Intelligent**

[![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

[Démo](#-démo) • [Installation](#-installation) • [Documentation](#-documentation) • [Algorithmes](#-algorithmes-de-recommandation) • [Contribuer](#-contribuer)

</div>

---

## 📖 Description

**CamerStream** est une plateforme de streaming innovante dédiée à la culture camerounaise, proposant un catalogue de films et musiques locaux enrichi d'un système de recommandation intelligent basé sur les techniques de **Data Mining**.

Ce projet a été développé dans le cadre du cours de Data Mining du **Master MASI** (Faculté des Sciences d'Agadir) sous la direction de **M. Mohamed NEMICHE**.

### 🎯 Objectifs du Projet

- Valoriser le patrimoine cinématographique et musical camerounais
- Appliquer les techniques de Data Mining à un cas concret
- Implémenter un système de recommandation hybride performant
- Offrir une expérience utilisateur personnalisée

---

## ✨ Fonctionnalités

### 🎥 Gestion de Contenu
- Catalogue de **500+ films** camerounais et internationaux
- Bibliothèque de **1000+ musiques** (Makossa, Bikutsi, Afrobeat, Hip-hop 237...)
- Recherche et filtrage par genre, artiste, année, langue
- Fiches détaillées avec descriptions, notes, durées

### 👤 Gestion Utilisateur
- Inscription et authentification sécurisée
- Profil utilisateur personnalisable
- Historique de visionnage/écoute
- Gestion des favoris
- Système de notation (1-5 étoiles)

### 🧠 Système de Recommandation Intelligent
- **3 algorithmes complémentaires** :
  - Règles d'Association (Apriori)
  - Clustering Utilisateurs (K-Means)
  - Filtrage par Contenu (Similarité Cosinus)
- Fusion hybride avec pondération optimisée
- Explication des recommandations ("Pourquoi ce contenu ?")
- Score de correspondance (% match)

### 💰 Système de Transaction
- Portefeuille virtuel (FCFA)
- Achat de contenus individuels
- Historique des transactions

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                         ARCHITECTURE CAMER STREAM                        │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│   ┌──────────────┐     ┌──────────────┐     ┌──────────────────────┐   │
│   │   FRONTEND   │────▶│   BACKEND    │────▶│   BASE DE DONNÉES    │   │
│   │  (Jinja2 +   │     │   (Flask)    │     │   (SQLite/PostgreSQL)│   │
│   │   Bootstrap) │     │              │     │                      │   │
│   └──────────────┘     └──────┬───────┘     └──────────────────────┘   │
│                               │                                          │
│                               ▼                                          │
│                    ┌──────────────────────┐                             │
│                    │  MOTEUR DE RECOMM.   │                             │
│                    │  ┌────────────────┐  │                             │
│                    │  │    Apriori     │  │                             │
│                    │  │    K-Means     │  │                             │
│                    │  │  Content-Based │  │                             │
│                    │  └────────────────┘  │                             │
│                    └──────────────────────┘                             │
│                                                                          │
└─────────────────────────────────────────────────────────────────────────┘
```

### Stack Technologique

| Composant | Technologie | Version |
|-----------|-------------|---------|
| **Backend** | Flask | 2.0+ |
| **ORM** | SQLAlchemy | 1.4+ |
| **Frontend** | Jinja2 + Bootstrap | 5.3 |
| **Base de données** | SQLite (dev) / PostgreSQL (prod) | - |
| **Data Science** | Pandas, Scikit-learn, mlxtend | - |
| **Authentification** | Flask-Login | 0.6+ |

---

## 📁 Structure du Projet

```
camer_stream/
│
├── app/                          # Application principale
│   ├── __init__.py              # Factory Flask
│   ├── models.py                # Modèles SQLAlchemy
│   ├── routes.py                # Routes et vues
│   ├── forms.py                 # Formulaires WTForms
│   │
│   ├── recommender/             # Moteur de recommandation
│   │   ├── __init__.py
│   │   ├── apriori_engine.py    # Règles d'association
│   │   ├── clustering.py        # K-Means utilisateurs
│   │   ├── content_based.py     # Filtrage par contenu
│   │   └── hybrid.py            # Fusion des algorithmes
│   │
│   ├── templates/               # Templates Jinja2
│   │   ├── base.html
│   │   ├── index.html
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── catalogue/
│   │   │   ├── films.html
│   │   │   └── musiques.html
│   │   └── user/
│   │       ├── profile.html
│   │       └── recommendations.html
│   │
│   └── static/                  # Fichiers statiques
│       ├── css/
│       │   └── style.css
│       ├── js/
│       │   └── main.js
│       └── images/
│
├── data/                        # Données
│   ├── films.csv               # Catalogue films
│   ├── musiques.csv            # Catalogue musiques
│   ├── users.csv               # Utilisateurs fictifs
│   ├── interactions.csv        # Historique interactions
│   └── generate_data.py        # Script génération données
│
├── tests/                       # Tests unitaires
│   ├── __init__.py
│   ├── test_models.py
│   ├── test_recommender.py
│   └── test_routes.py
│
├── docs/                        # Documentation
│   ├── ALGORITHMES.md          # Détail des algorithmes
│   ├── API.md                  # Documentation API
│   └── CONTRIBUTING.md         # Guide contribution
│
├── config.py                    # Configuration
├── requirements.txt             # Dépendances Python
├── run.py                       # Point d'entrée
├── seed_database.py            # Initialisation BDD
└── README.md                    # Ce fichier
```

---

## 🚀 Installation

### Prérequis

- Python 3.9 ou supérieur
- pip (gestionnaire de paquets Python)
- Git

### Installation Locale

1. **Cloner le repository**
```bash
git clone https://github.com/votre-username/camer_stream.git
cd camer_stream
```

2. **Créer un environnement virtuel**
```bash
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Configurer les variables d'environnement**
```bash
cp .env.example .env
# Éditer .env avec vos paramètres
```

5. **Initialiser la base de données**
```bash
python seed_database.py
```

6. **Lancer l'application**
```bash
python run.py
```

7. **Accéder à l'application**
```
http://localhost:5000
```

### Compte de Test

```
Email: demo@camerstream.cm
Mot de passe: demo123
Solde: 15000 FCFA
```

---

## 🧠 Algorithmes de Recommandation

### Vue d'Ensemble

Le système utilise une approche **hybride** combinant trois algorithmes complémentaires, chacun capturant un aspect différent des préférences utilisateur.

```
Score_Final = (Apriori × 0.40) + (Content-Based × 0.35) + (Clustering × 0.25)
```

### 1. Règles d'Association (Apriori) - 40%

**Principe** : Découvrir des patterns de co-consommation.

> "Les utilisateurs qui ont regardé le film A ont aussi regardé le film B"

**Métriques** :
- **Support** : Fréquence d'apparition du pattern (min: 5%)
- **Confiance** : Fiabilité de la règle (min: 50%)
- **Lift** : Force de la corrélation (min: 1.5)

**Exemple** :
```
Règle: {Le Blanc d'Eyenga} → {Paris à tout prix}
Support: 15% | Confiance: 72% | Lift: 2.3
```

### 2. Filtrage par Contenu - 35%

**Principe** : Recommander des contenus similaires à ceux appréciés.

**Caractéristiques utilisées** :
- Genre (Comédie, Drame, Action...)
- Origine (Cameroun, France, USA...)
- Langue (Français, Anglais, Ewondo...)
- Année de sortie
- Artiste/Réalisateur

**Calcul** : Similarité Cosinus
```
cos(θ) = (A · B) / (||A|| × ||B||)
```

### 3. Clustering Utilisateurs (K-Means) - 25%

**Principe** : Regrouper les utilisateurs similaires et recommander ce que les "voisins" ont aimé.

**Clusters identifiés** (K=5) :
1. 🎬 **Cinéphiles Camerounais** - Fans de films locaux
2. 🎵 **Fans d'Afrobeat** - Amateurs de musique moderne
3. 🥁 **Mélomanes Makossa** - Préférence traditionnelle
4. 🌍 **Cinéphiles Internationaux** - Goûts éclectiques
5. 🔍 **Découvreurs** - Comportement exploratoire

---

## 📊 Modèle de Données

### Schéma Relationnel

```
┌─────────────────┐       ┌─────────────────┐       ┌─────────────────┐
│   utilisateurs  │       │     films       │       │    musiques     │
├─────────────────┤       ├─────────────────┤       ├─────────────────┤
│ id (PK)         │       │ id (PK)         │       │ id (PK)         │
│ nom             │       │ titre           │       │ titre           │
│ email           │       │ genre           │       │ artiste         │
│ password_hash   │       │ origine         │       │ genre           │
│ age             │       │ langue          │       │ langue          │
│ ville           │       │ annee           │       │ annee           │
│ solde           │       │ realisateur     │       │ duree           │
│ cluster_id      │       │ description     │       │ description     │
│ date_inscription│       │ prix            │       │ prix            │
└────────┬────────┘       └────────┬────────┘       └────────┬────────┘
         │                         │                         │
         └─────────────────────────┼─────────────────────────┘
                                   │
                                   ▼
                    ┌─────────────────────────────┐
                    │        interactions         │
                    ├─────────────────────────────┤
                    │ id (PK)                     │
                    │ user_id (FK)                │
                    │ content_type (film/musique) │
                    │ content_id (FK)             │
                    │ action (achat/vue/favori)   │
                    │ rating (1-5)                │
                    │ timestamp                   │
                    └─────────────────────────────┘
```

### Pondération des Actions

| Action | Poids | Justification |
|--------|-------|---------------|
| Achat | 5 | Engagement financier maximal |
| Visionnage complet | 4 | Contenu apprécié |
| Ajout aux favoris | 4 | Intention de revoir |
| Note donnée | 3 | Feedback explicite |
| Partage | 3 | Recommandation sociale |
| Visionnage partiel | 2 | Intérêt modéré |
| Clic sans suite | 1 | Simple curiosité |

---

## 🎨 Captures d'Écran

### Page d'Accueil
![Home](docs/screenshots/home.png)

### Catalogue Films
![Films](docs/screenshots/films.png)

### Recommandations Personnalisées
![Recommendations](docs/screenshots/recommendations.png)

### Page Algorithmes
![Algorithms](docs/screenshots/algorithms.png)

---

## 📡 API Endpoints

### Authentification

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/auth/register` | Inscription |
| POST | `/auth/login` | Connexion |
| GET | `/auth/logout` | Déconnexion |

### Contenus

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/films` | Liste des films |
| GET | `/api/films/<id>` | Détail d'un film |
| GET | `/api/musiques` | Liste des musiques |
| GET | `/api/musiques/<id>` | Détail d'une musique |

### Recommandations

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/recommendations` | Recommandations personnalisées |
| GET | `/api/recommendations/films` | Recommandations films |
| GET | `/api/recommendations/musiques` | Recommandations musiques |

### Utilisateur

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/user/profile` | Profil utilisateur |
| POST | `/api/user/purchase` | Achat de contenu |
| POST | `/api/user/favorite` | Ajouter aux favoris |
| POST | `/api/user/rate` | Noter un contenu |

---

## 🧪 Tests

### Exécuter les tests

```bash
# Tous les tests
pytest

# Tests avec couverture
pytest --cov=app tests/

# Tests spécifiques
pytest tests/test_recommender.py -v
```

### Structure des tests

```
tests/
├── test_models.py          # Tests des modèles
├── test_recommender.py     # Tests des algorithmes
├── test_routes.py          # Tests des routes
└── conftest.py             # Fixtures pytest
```

---

## 📈 Performances

### Métriques du Système de Recommandation

| Métrique | Valeur |
|----------|--------|
| Règles Apriori générées | 47 |
| Score Silhouette (Clustering) | 0.42 |
| Temps de génération recommandations | < 200ms |
| Précision@10 | 0.68 |

### Optimisations

- Cache des recommandations (Redis en production)
- Pré-calcul des matrices de similarité
- Index sur les colonnes fréquemment requêtées

---

## 🤝 Contribuer

Les contributions sont les bienvenues ! Consultez [CONTRIBUTING.md](docs/CONTRIBUTING.md) pour les guidelines.

### Processus de Contribution

1. Fork le projet
2. Créer une branche (`git checkout -b feature/AmazingFeature`)
3. Commit les changements (`git commit -m 'Add AmazingFeature'`)
4. Push sur la branche (`git push origin feature/AmazingFeature`)
5. Ouvrir une Pull Request

---

## 📝 Licence

Ce projet est sous licence MIT. Voir le fichier [LICENSE](LICENSE) pour plus de détails.

---

## 👥 Auteurs

- **[Votre Nom]** - *Développeur Principal* - [GitHub](https://github.com/votre-username)

### Encadrement

- **M. Mohamed NEMICHE** - *Professeur de Data Mining* - Faculté des Sciences d'Agadir

---

## 🙏 Remerciements

- M. Mohamed NEMICHE pour le cours de Data Mining
- La communauté Flask et Python
- Les artistes et cinéastes camerounais qui inspirent ce projet

---

## 📚 Références

1. NEMICHE, M. (2014-2015). *Cours de Data Mining*, Master MASI
2. AGRAWAL, R., & SRIKANT, R. (1994). *Fast Algorithms for Mining Association Rules*
3. MacQUEEN, J. (1967). *Some methods for classification and analysis of multivariate observations*
4. RICCI, F., ROKACH, L., & SHAPIRA, B. (2015). *Recommender Systems Handbook*

---

<div align="center">

**⭐ Si ce projet vous plaît, n'hésitez pas à lui donner une étoile !**

Made with ❤️ in Cameroon 🇨🇲

</div>

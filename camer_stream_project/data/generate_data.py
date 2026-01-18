"""
Générateur de données fictives pour CamerStream
Crée des films, musiques, utilisateurs et interactions réalistes
dans le contexte camerounais
"""
import random
import csv
from datetime import datetime, timedelta

# ==================== DONNÉES FILMS ====================

FILMS_CAMEROUNAIS = [
    {"titre": "Le Blanc d'Eyenga", "genre": "Comédie", "realisateur": "Thierry Ntamack", "annee": 2022, "langue": "Français/Ewondo"},
    {"titre": "Minga et la Cuillère Cassée", "genre": "Drame", "realisateur": "Claye Edou", "annee": 2021, "langue": "Français/Bassa"},
    {"titre": "Paris à tout prix", "genre": "Comédie", "realisateur": "Joséphine Ndagnou", "annee": 2013, "langue": "Français"},
    {"titre": "Quartier Mozart", "genre": "Comédie", "realisateur": "Jean-Pierre Bekolo", "annee": 1992, "langue": "Français"},
    {"titre": "Le Président", "genre": "Drame", "realisateur": "Jean-Pierre Bekolo", "annee": 2013, "langue": "Français"},
    {"titre": "Une Affaire de Nègres", "genre": "Drame", "realisateur": "Osvalde Lewat", "annee": 2008, "langue": "Français"},
    {"titre": "Le Silence de la Forêt", "genre": "Drame", "realisateur": "Bassek Ba Kobhio", "annee": 2003, "langue": "Français"},
    {"titre": "Clando", "genre": "Drame", "realisateur": "Jean-Marie Teno", "annee": 1996, "langue": "Français"},
    {"titre": "Les Saignantes", "genre": "Thriller", "realisateur": "Jean-Pierre Bekolo", "annee": 2005, "langue": "Français"},
    {"titre": "Mama Africa", "genre": "Documentaire", "realisateur": "Jean-Marie Teno", "annee": 2002, "langue": "Français"},
    {"titre": "Le Mariage de Figaro", "genre": "Comédie", "realisateur": "Daniel Kamwa", "annee": 1998, "langue": "Français"},
    {"titre": "Pousse-Pousse", "genre": "Comédie", "realisateur": "Daniel Kamwa", "annee": 1975, "langue": "Français"},
    {"titre": "Notre Fille", "genre": "Drame", "realisateur": "Daniel Kamwa", "annee": 1980, "langue": "Français"},
    {"titre": "Afrique, Je Te Plumerai", "genre": "Documentaire", "realisateur": "Jean-Marie Teno", "annee": 1992, "langue": "Français"},
    {"titre": "La Reine Blanche", "genre": "Drame", "realisateur": "Narcisse Wandji", "annee": 2015, "langue": "Français"},
    {"titre": "Le Testament", "genre": "Drame", "realisateur": "Thierry Ntamack", "annee": 2019, "langue": "Français"},
    {"titre": "Confidences", "genre": "Romance", "realisateur": "Thierry Ntamack", "annee": 2017, "langue": "Français"},
    {"titre": "Acha", "genre": "Drame", "realisateur": "Simon Ndzana", "annee": 2016, "langue": "Français/Fulfuldé"},
    {"titre": "Ninah's Dowry", "genre": "Drame", "realisateur": "Victor Viyuoh", "annee": 2012, "langue": "Anglais/Pidgin"},
    {"titre": "Broken Chair", "genre": "Drame", "realisateur": "Divine Mbam", "annee": 2018, "langue": "Anglais"},
]

FILMS_INTERNATIONAUX = [
    {"titre": "Black Panther", "genre": "Action", "realisateur": "Ryan Coogler", "annee": 2018, "langue": "Anglais", "origine": "USA"},
    {"titre": "Coming to America", "genre": "Comédie", "realisateur": "John Landis", "annee": 1988, "langue": "Anglais", "origine": "USA"},
    {"titre": "La Nuit de la Vérité", "genre": "Drame", "realisateur": "Fanta Nacro", "annee": 2004, "langue": "Français", "origine": "Burkina Faso"},
    {"titre": "Timbuktu", "genre": "Drame", "realisateur": "Abderrahmane Sissako", "annee": 2014, "langue": "Français/Arabe", "origine": "Mauritanie"},
    {"titre": "Atlantique", "genre": "Drame", "realisateur": "Mati Diop", "annee": 2019, "langue": "Wolof/Français", "origine": "Sénégal"},
    {"titre": "Félicité", "genre": "Drame", "realisateur": "Alain Gomis", "annee": 2017, "langue": "Lingala/Français", "origine": "Sénégal/RDC"},
    {"titre": "Queen of Katwe", "genre": "Drame", "realisateur": "Mira Nair", "annee": 2016, "langue": "Anglais", "origine": "USA/Ouganda"},
    {"titre": "Beasts of No Nation", "genre": "Drame", "realisateur": "Cary Fukunaga", "annee": 2015, "langue": "Anglais", "origine": "USA/Ghana"},
    {"titre": "The Boy Who Harnessed the Wind", "genre": "Drame", "realisateur": "Chiwetel Ejiofor", "annee": 2019, "langue": "Anglais", "origine": "UK/Malawi"},
    {"titre": "Rafiki", "genre": "Romance", "realisateur": "Wanuri Kahiu", "annee": 2018, "langue": "Swahili/Anglais", "origine": "Kenya"},
    {"titre": "Lionheart", "genre": "Comédie", "realisateur": "Genevieve Nnaji", "annee": 2018, "langue": "Anglais/Igbo", "origine": "Nigeria"},
    {"titre": "The Wedding Party", "genre": "Comédie", "realisateur": "Kemi Adetiba", "annee": 2016, "langue": "Anglais/Yoruba", "origine": "Nigeria"},
    {"titre": "King of Boys", "genre": "Thriller", "realisateur": "Kemi Adetiba", "annee": 2018, "langue": "Anglais/Yoruba", "origine": "Nigeria"},
    {"titre": "Vaya", "genre": "Drame", "realisateur": "Akin Omotoso", "annee": 2016, "langue": "Zulu/Anglais", "origine": "Afrique du Sud"},
    {"titre": "Tsotsi", "genre": "Drame", "realisateur": "Gavin Hood", "annee": 2005, "langue": "Zulu/Anglais", "origine": "Afrique du Sud"},
]

# ==================== DONNÉES MUSIQUES ====================

MUSIQUES_DATA = [
    # Afrobeat/Afropop
    {"titre": "Mimbayeur", "artiste": "Locko", "genre": "Afrobeat", "annee": 2023, "langue": "Français", "duree": 225},
    {"titre": "Ndutu", "artiste": "Locko", "genre": "Afrobeat", "annee": 2019, "langue": "Français", "duree": 210},
    {"titre": "Sawa Romance", "artiste": "Locko", "genre": "Afrobeat", "annee": 2021, "langue": "Français", "duree": 198},
    {"titre": "Jamais Jamais", "artiste": "Charlotte Dipanda", "genre": "Variété", "annee": 2020, "langue": "Français", "duree": 252},
    {"titre": "Sista", "artiste": "Charlotte Dipanda", "genre": "Variété", "annee": 2018, "langue": "Français", "duree": 235},
    {"titre": "Coller la Petite", "artiste": "Franko", "genre": "Afrobeat", "annee": 2016, "langue": "Camfranglais", "duree": 210},
    {"titre": "La Sauce", "artiste": "Tenor", "genre": "Hip-hop 237", "annee": 2019, "langue": "Français", "duree": 195},
    {"titre": "Do Le Dab", "artiste": "Tenor", "genre": "Hip-hop 237", "annee": 2020, "langue": "Français", "duree": 188},
    {"titre": "Bad Man", "artiste": "Tenor", "genre": "Hip-hop 237", "annee": 2021, "langue": "Français", "duree": 205},
    {"titre": "Bololo", "artiste": "Salatiel", "genre": "Afrobeat", "annee": 2018, "langue": "Anglais/Français", "duree": 215},
    {"titre": "Africa Represented", "artiste": "Salatiel", "genre": "Afrobeat", "annee": 2019, "langue": "Anglais", "duree": 230},
    {"titre": "Sans Complexe", "artiste": "Blanche Bailly", "genre": "Afrobeat", "annee": 2021, "langue": "Français", "duree": 220},
    {"titre": "Mimbayeur", "artiste": "Blanche Bailly", "genre": "Afrobeat", "annee": 2019, "langue": "Français", "duree": 208},
    {"titre": "Motherland", "artiste": "Mr Leo", "genre": "Afrobeat", "annee": 2020, "langue": "Pidgin/Français", "duree": 240},
    {"titre": "E Go Better", "artiste": "Mr Leo", "genre": "Afrobeat", "annee": 2018, "langue": "Pidgin", "duree": 225},
    {"titre": "On Va Gérer", "artiste": "Mr Leo", "genre": "Afrobeat", "annee": 2017, "langue": "Français", "duree": 212},
    
    # Makossa
    {"titre": "Soul Makossa", "artiste": "Manu Dibango", "genre": "Makossa", "annee": 1972, "langue": "Instrumental", "duree": 320},
    {"titre": "Pala Pala", "artiste": "Manu Dibango", "genre": "Makossa", "annee": 1972, "langue": "Instrumental", "duree": 285},
    {"titre": "Africadelic", "artiste": "Manu Dibango", "genre": "Makossa", "annee": 1973, "langue": "Instrumental", "duree": 310},
    {"titre": "Je T'aime", "artiste": "Petit Pays", "genre": "Makossa", "annee": 1998, "langue": "Français", "duree": 275},
    {"titre": "On Va Voir", "artiste": "Petit Pays", "genre": "Makossa", "annee": 2000, "langue": "Français", "duree": 290},
    {"titre": "Ça Fait Mal", "artiste": "Petit Pays", "genre": "Makossa", "annee": 1995, "langue": "Français", "duree": 268},
    {"titre": "Sans Famille", "artiste": "Ben Decca", "genre": "Makossa", "annee": 1990, "langue": "Français", "duree": 295},
    {"titre": "Essingan", "artiste": "Ben Decca", "genre": "Makossa", "annee": 1988, "langue": "Français/Douala", "duree": 280},
    
    # Bikutsi
    {"titre": "Nyangara", "artiste": "Lady Ponce", "genre": "Bikutsi", "annee": 2015, "langue": "Ewondo", "duree": 285},
    {"titre": "Menina", "artiste": "Lady Ponce", "genre": "Bikutsi", "annee": 2012, "langue": "Ewondo/Français", "duree": 270},
    {"titre": "Roger Milla", "artiste": "Lady Ponce", "genre": "Bikutsi", "annee": 2018, "langue": "Français", "duree": 255},
    {"titre": "La Femme de Mon Mari", "artiste": "K-Tino", "genre": "Bikutsi", "annee": 1998, "langue": "Français", "duree": 265},
    {"titre": "Oya", "artiste": "K-Tino", "genre": "Bikutsi", "annee": 2000, "langue": "Ewondo", "duree": 278},
    {"titre": "Zangalewa", "artiste": "Golden Sounds", "genre": "Bikutsi", "annee": 1986, "langue": "Fang", "duree": 245},
    
    # Hip-hop 237
    {"titre": "Hein Père", "artiste": "Stanley Enow", "genre": "Hip-hop 237", "annee": 2013, "langue": "Camfranglais", "duree": 230},
    {"titre": "Tumbu Boss", "artiste": "Stanley Enow", "genre": "Hip-hop 237", "annee": 2014, "langue": "Pidgin/Français", "duree": 215},
    {"titre": "My Way", "artiste": "Stanley Enow", "genre": "Hip-hop 237", "annee": 2015, "langue": "Anglais", "duree": 225},
    {"titre": "Et P8 Koi?", "artiste": "Jovi", "genre": "Hip-hop 237", "annee": 2012, "langue": "Camfranglais", "duree": 200},
    {"titre": "Don 4 Kwat", "artiste": "Jovi", "genre": "Hip-hop 237", "annee": 2015, "langue": "Pidgin", "duree": 218},
    {"titre": "Pimenté", "artiste": "Jovi", "genre": "Hip-hop 237", "annee": 2018, "langue": "Français", "duree": 205},
    {"titre": "Ça C'est Dieu", "artiste": "Maahlox Le Vibeur", "genre": "Hip-hop 237", "annee": 2017, "langue": "Français", "duree": 195},
    {"titre": "Compte Pas Sur Moi", "artiste": "Maahlox Le Vibeur", "genre": "Hip-hop 237", "annee": 2019, "langue": "Français", "duree": 208},
    
    # Gospel
    {"titre": "Calée", "artiste": "Daphne", "genre": "Gospel", "annee": 2015, "langue": "Français", "duree": 248},
    {"titre": "Jusqu'à la Mort", "artiste": "Daphne", "genre": "Gospel", "annee": 2018, "langue": "Français", "duree": 262},
    {"titre": "Merci Seigneur", "artiste": "Indira", "genre": "Gospel", "annee": 2016, "langue": "Français", "duree": 275},
    {"titre": "Tu Es Digne", "artiste": "Indira", "genre": "Gospel", "annee": 2019, "langue": "Français", "duree": 288},
    
    # RnB
    {"titre": "Validé", "artiste": "Tayc", "genre": "RnB", "annee": 2020, "langue": "Français", "duree": 198},
    {"titre": "Le Temps", "artiste": "Tayc", "genre": "RnB", "annee": 2021, "langue": "Français", "duree": 215},
    {"titre": "J'ai Menti", "artiste": "Rinyu", "genre": "RnB", "annee": 2019, "langue": "Français", "duree": 225},
]

# ==================== DONNÉES UTILISATEURS ====================

PRENOMS_CAMEROUNAIS = [
    "Jean", "Pierre", "Paul", "Marie", "Jeanne", "François", "Emmanuel", "Daniel",
    "Joseph", "Alain", "André", "Michel", "Marcel", "Henri", "Louis", "Charles",
    "Yvonne", "Marguerite", "Thérèse", "Anne", "Bernadette", "Cécile", "Béatrice",
    "Ngono", "Ngando", "Mbarga", "Ekani", "Atangana", "Ewane", "Nkeng", "Fotso",
    "Kamdem", "Tchamba", "Ngoumou", "Ondoua", "Mvondo", "Nkoulou", "Mbouda", "Tabi"
]

NOMS_CAMEROUNAIS = [
    "Nguema", "Mbarga", "Ekane", "Atangana", "Mvondo", "Nkoulou", "Ondoua", "Fouda",
    "Ngoumou", "Messi", "Ngando", "Ewane", "Nkeng", "Fotso", "Kamdem", "Tchamba",
    "Tabi", "Mbouda", "Njoya", "Nji", "Kouam", "Talla", "Yonta", "Manga", "Bella",
    "Ndjock", "Dikongue", "Essomba", "Zang", "Abega", "Elong", "Biloa", "Mefire"
]

VILLES = ["Douala", "Yaoundé", "Bafoussam", "Bamenda", "Garoua", "Maroua", "Buea", "Limbé", "Kribi", "Ebolowa"]


def generate_films_csv(filename="data/films.csv"):
    """Générer le fichier CSV des films"""
    films = []
    film_id = 1
    
    # Films camerounais
    for film in FILMS_CAMEROUNAIS:
        films.append({
            'id': film_id,
            'titre': film['titre'],
            'genre': film['genre'],
            'origine': 'Cameroun',
            'langue': film['langue'],
            'annee': film['annee'],
            'duree_min': random.randint(85, 140),
            'realisateur': film['realisateur'],
            'description': f"Un {film['genre'].lower()} camerounais réalisé par {film['realisateur']}.",
            'prix': random.choice([1500, 2000, 2500]),
            'note_moyenne': round(random.uniform(3.5, 5.0), 1),
            'nb_notes': random.randint(10, 500)
        })
        film_id += 1
    
    # Films internationaux
    for film in FILMS_INTERNATIONAUX:
        films.append({
            'id': film_id,
            'titre': film['titre'],
            'genre': film['genre'],
            'origine': film.get('origine', 'International'),
            'langue': film['langue'],
            'annee': film['annee'],
            'duree_min': random.randint(90, 150),
            'realisateur': film['realisateur'],
            'description': f"Un {film['genre'].lower()} de {film.get('origine', 'International')}.",
            'prix': random.choice([2000, 2500, 3000, 3500]),
            'note_moyenne': round(random.uniform(3.8, 5.0), 1),
            'nb_notes': random.randint(50, 1000)
        })
        film_id += 1
    
    # Écrire le CSV
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=films[0].keys())
        writer.writeheader()
        writer.writerows(films)
    
    print(f"✅ {len(films)} films générés dans {filename}")
    return films


def generate_musiques_csv(filename="data/musiques.csv"):
    """Générer le fichier CSV des musiques"""
    musiques = []
    
    for i, musique in enumerate(MUSIQUES_DATA, 1):
        musiques.append({
            'id': i,
            'titre': musique['titre'],
            'artiste': musique['artiste'],
            'genre': musique['genre'],
            'langue': musique['langue'],
            'annee': musique['annee'],
            'duree_sec': musique['duree'],
            'album': f"Album de {musique['artiste']}",
            'description': f"Un titre {musique['genre']} de {musique['artiste']}.",
            'prix': 500,
            'note_moyenne': round(random.uniform(3.5, 5.0), 1),
            'nb_notes': random.randint(20, 800)
        })
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=musiques[0].keys())
        writer.writeheader()
        writer.writerows(musiques)
    
    print(f"✅ {len(musiques)} musiques générées dans {filename}")
    return musiques


def generate_users_csv(filename="data/users.csv", n=200):
    """Générer le fichier CSV des utilisateurs"""
    users = []
    
    for i in range(1, n + 1):
        prenom = random.choice(PRENOMS_CAMEROUNAIS)
        nom = random.choice(NOMS_CAMEROUNAIS)
        
        users.append({
            'id': i,
            'nom': f"{prenom} {nom}",
            'email': f"{prenom.lower()}.{nom.lower()}{i}@email.cm",
            'age': random.randint(18, 55),
            'sexe': random.choice(['M', 'F']),
            'ville': random.choice(VILLES),
            'solde': random.randint(5000, 30000),
            'cluster_id': random.randint(0, 4)
        })
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=users[0].keys())
        writer.writeheader()
        writer.writerows(users)
    
    print(f"✅ {len(users)} utilisateurs générés dans {filename}")
    return users


def generate_interactions_csv(filename="data/interactions.csv", users=None, films=None, musiques=None):
    """Générer le fichier CSV des interactions"""
    if users is None or films is None or musiques is None:
        print("❌ Données manquantes pour générer les interactions")
        return
    
    interactions = []
    interaction_id = 1
    
    actions = ['achat', 'vue_complete', 'vue_partielle', 'favori', 'clic']
    action_weights = [0.15, 0.25, 0.20, 0.15, 0.25]  # Probabilités
    
    for user in users:
        # Nombre d'interactions par utilisateur (entre 5 et 30)
        n_interactions = random.randint(5, 30)
        
        # Préférence de l'utilisateur basée sur son cluster
        cluster = user['cluster_id']
        
        for _ in range(n_interactions):
            # Décider si c'est un film ou une musique
            is_film = random.random() < 0.4  # 40% films, 60% musiques
            
            if is_film:
                content = random.choice(films)
                content_type = 'film'
                content_id = content['id']
            else:
                content = random.choice(musiques)
                content_type = 'musique'
                content_id = content['id']
            
            # Action aléatoire pondérée
            action = random.choices(actions, weights=action_weights)[0]
            
            # Note (seulement pour certaines actions)
            rating = None
            if action in ['achat', 'vue_complete'] and random.random() < 0.6:
                rating = random.randint(3, 5)
            
            # Pourcentage vu
            if action == 'vue_complete':
                pourcentage = random.randint(80, 100)
            elif action == 'vue_partielle':
                pourcentage = random.randint(20, 79)
            else:
                pourcentage = 0
            
            # Date aléatoire dans les 6 derniers mois
            days_ago = random.randint(0, 180)
            timestamp = datetime.now() - timedelta(days=days_ago)
            
            interactions.append({
                'id': interaction_id,
                'user_id': user['id'],
                'content_type': content_type,
                'content_id': content_id,
                'action': action,
                'rating': rating,
                'pourcentage_vu': pourcentage,
                'timestamp': timestamp.isoformat()
            })
            interaction_id += 1
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=interactions[0].keys())
        writer.writeheader()
        writer.writerows(interactions)
    
    print(f"✅ {len(interactions)} interactions générées dans {filename}")
    return interactions


def main():
    """Générer toutes les données"""
    import os
    
    # Créer le dossier data si nécessaire
    os.makedirs('data', exist_ok=True)
    
    print("🎬 Génération des données CamerStream...")
    print("-" * 40)
    
    films = generate_films_csv()
    musiques = generate_musiques_csv()
    users = generate_users_csv()
    interactions = generate_interactions_csv(users=users, films=films, musiques=musiques)
    
    print("-" * 40)
    print("✅ Génération terminée !")
    print(f"   - {len(films)} films")
    print(f"   - {len(musiques)} musiques")
    print(f"   - {len(users)} utilisateurs")
    print(f"   - {len(interactions)} interactions")


if __name__ == '__main__':
    main()

"""
Script d'initialisation de la base de données CamerStream
Charge les données fictives depuis les fichiers CSV
"""
import csv
import os
import sys
from datetime import datetime

# Ajouter le répertoire parent au path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, Film, Musique, Interaction, UserCluster


def load_films(filename='data/films.csv'):
    """Charger les films depuis le CSV"""
    if not os.path.exists(filename):
        print(f"⚠️  Fichier {filename} non trouvé. Exécutez d'abord: python data/generate_data.py")
        return 0
    
    count = 0
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            film = Film(
                id=int(row['id']),
                titre=row['titre'],
                genre=row['genre'],
                origine=row['origine'],
                langue=row['langue'],
                annee=int(row['annee']) if row['annee'] else None,
                duree_min=int(row['duree_min']) if row['duree_min'] else None,
                realisateur=row['realisateur'],
                description=row['description'],
                prix=float(row['prix']),
                note_moyenne=float(row['note_moyenne']),
                nb_notes=int(row['nb_notes'])
            )
            db.session.add(film)
            count += 1
    
    db.session.commit()
    return count


def load_musiques(filename='data/musiques.csv'):
    """Charger les musiques depuis le CSV"""
    if not os.path.exists(filename):
        print(f"⚠️  Fichier {filename} non trouvé. Exécutez d'abord: python data/generate_data.py")
        return 0
    
    count = 0
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            musique = Musique(
                id=int(row['id']),
                titre=row['titre'],
                artiste=row['artiste'],
                genre=row['genre'],
                langue=row['langue'],
                annee=int(row['annee']) if row['annee'] else None,
                duree_sec=int(row['duree_sec']) if row['duree_sec'] else None,
                album=row['album'],
                description=row['description'],
                prix=float(row['prix']),
                note_moyenne=float(row['note_moyenne']),
                nb_notes=int(row['nb_notes'])
            )
            db.session.add(musique)
            count += 1
    
    db.session.commit()
    return count


def load_users(filename='data/users.csv'):
    """Charger les utilisateurs depuis le CSV"""
    if not os.path.exists(filename):
        print(f"⚠️  Fichier {filename} non trouvé. Exécutez d'abord: python data/generate_data.py")
        return 0
    
    count = 0
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            user = User(
                id=int(row['id']),
                nom=row['nom'],
                email=row['email'],
                age=int(row['age']) if row['age'] else None,
                sexe=row['sexe'],
                ville=row['ville'],
                solde=float(row['solde']),
                cluster_id=int(row['cluster_id'])
            )
            user.set_password('password123')  # Mot de passe par défaut
            db.session.add(user)
            count += 1
    
    db.session.commit()
    return count


def load_interactions(filename='data/interactions.csv'):
    """Charger les interactions depuis le CSV"""
    if not os.path.exists(filename):
        print(f"⚠️  Fichier {filename} non trouvé. Exécutez d'abord: python data/generate_data.py")
        return 0
    
    count = 0
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            interaction = Interaction(
                id=int(row['id']),
                user_id=int(row['user_id']),
                content_type=row['content_type'],
                content_id=int(row['content_id']),
                action=row['action'],
                rating=int(row['rating']) if row['rating'] else None,
                pourcentage_vu=int(row['pourcentage_vu']) if row['pourcentage_vu'] else 0,
                timestamp=datetime.fromisoformat(row['timestamp']) if row['timestamp'] else datetime.utcnow()
            )
            db.session.add(interaction)
            count += 1
    
    db.session.commit()
    return count


def create_clusters():
    """Créer les informations des clusters"""
    clusters_data = [
        (0, "Cinéphiles Camerounais", "Amateurs de films camerounais, comédies et drames sociaux locaux"),
        (1, "Fans d'Afrobeat", "Passionnés de musique Afrobeat moderne et Hip-hop 237"),
        (2, "Mélomanes Makossa", "Préférence pour la musique traditionnelle : Makossa, Bikutsi"),
        (3, "Cinéphiles Internationaux", "Goûts éclectiques, consommation de films internationaux"),
        (4, "Découvreurs", "Nouveaux utilisateurs avec comportement exploratoire")
    ]
    
    for cluster_id, name, description in clusters_data:
        cluster = UserCluster(
            cluster_id=cluster_id,
            name=name,
            description=description,
            nb_users=User.query.filter_by(cluster_id=cluster_id).count()
        )
        db.session.add(cluster)
    
    db.session.commit()
    return len(clusters_data)


def create_demo_user():
    """Créer un utilisateur de démonstration"""
    demo = User.query.filter_by(email='demo@camerstream.cm').first()
    if not demo:
        demo = User(
            nom='Utilisateur Démo',
            email='demo@camerstream.cm',
            age=28,
            sexe='M',
            ville='Douala',
            solde=15000,
            cluster_id=0
        )
        demo.set_password('demo123')
        db.session.add(demo)
        db.session.commit()
        print("✅ Utilisateur démo créé (demo@camerstream.cm / demo123)")
    return demo


def seed_database():
    """Initialiser la base de données complète"""
    print("🎬 Initialisation de la base de données CamerStream...")
    print("-" * 50)
    
    # Supprimer les données existantes
    print("🗑️  Nettoyage des données existantes...")
    db.drop_all()
    db.create_all()
    
    # Charger les données
    print("\n📥 Chargement des données...")
    
    films_count = load_films()
    print(f"   ✅ {films_count} films chargés")
    
    musiques_count = load_musiques()
    print(f"   ✅ {musiques_count} musiques chargées")
    
    users_count = load_users()
    print(f"   ✅ {users_count} utilisateurs chargés")
    
    interactions_count = load_interactions()
    print(f"   ✅ {interactions_count} interactions chargées")
    
    clusters_count = create_clusters()
    print(f"   ✅ {clusters_count} clusters créés")
    
    # Créer l'utilisateur démo
    print("\n👤 Création de l'utilisateur démo...")
    create_demo_user()
    
    print("\n" + "-" * 50)
    print("✅ Base de données initialisée avec succès !")
    print("\n📌 Compte de test:")
    print("   Email: demo@camerstream.cm")
    print("   Mot de passe: demo123")
    print("   Solde: 15,000 FCFA")


if __name__ == '__main__':
    app = create_app('development')
    with app.app_context():
        seed_database()

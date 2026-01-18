"""
Configuration des tests pytest pour CamerStream
"""
import pytest
from app import create_app, db
from app.models import User, Film, Musique, Interaction


@pytest.fixture
def app():
    """Créer une instance de l'application pour les tests"""
    app = create_app('testing')
    
    with app.app_context():
        db.create_all()
        yield app
        db.drop_all()


@pytest.fixture
def client(app):
    """Client de test"""
    return app.test_client()


@pytest.fixture
def runner(app):
    """Runner CLI de test"""
    return app.test_cli_runner()


@pytest.fixture
def user(app):
    """Créer un utilisateur de test"""
    with app.app_context():
        user = User(
            nom='Test User',
            email='test@example.cm',
            ville='Douala',
            solde=15000
        )
        user.set_password('password123')
        db.session.add(user)
        db.session.commit()
        db.session.refresh(user)
        return user


@pytest.fixture
def sample_user(app):
    """Créer un utilisateur de test (alias)"""
    with app.app_context():
        user = User(
            nom='Test User',
            email='test@test.com',
            ville='Douala',
            solde=10000
        )
        user.set_password('testpassword')
        db.session.add(user)
        db.session.commit()
        return user


@pytest.fixture
def films(app):
    """Créer plusieurs films de test"""
    with app.app_context():
        films_data = [
            {
                'titre': "Le Blanc d'Eyenga",
                'genre': 'Comédie',
                'origine': 'Cameroun',
                'langue': 'Français/Ewondo',
                'annee': 2022,
                'realisateur': 'Thierry Ntamack',
                'prix': 2500
            },
            {
                'titre': 'Quartier Mozart',
                'genre': 'Comédie',
                'origine': 'Cameroun',
                'langue': 'Français',
                'annee': 1992,
                'realisateur': 'Jean-Pierre Bekolo',
                'prix': 1500
            },
            {
                'titre': 'Black Panther',
                'genre': 'Action',
                'origine': 'USA',
                'langue': 'Anglais',
                'annee': 2018,
                'realisateur': 'Ryan Coogler',
                'prix': 3500
            }
        ]
        
        films = []
        for data in films_data:
            film = Film(**data)
            db.session.add(film)
            films.append(film)
        
        db.session.commit()
        for film in films:
            db.session.refresh(film)
        return films


@pytest.fixture
def sample_film(app):
    """Créer un film de test"""
    with app.app_context():
        film = Film(
            titre='Film Test',
            genre='Comédie',
            origine='Cameroun',
            langue='Français',
            annee=2023,
            prix=2000,
            note_moyenne=4.5
        )
        db.session.add(film)
        db.session.commit()
        return film


@pytest.fixture
def musiques(app):
    """Créer plusieurs musiques de test"""
    with app.app_context():
        musiques_data = [
            {
                'titre': 'Mimbayeur',
                'artiste': 'Locko',
                'genre': 'Afrobeat',
                'langue': 'Français',
                'annee': 2023,
                'duree_sec': 225,
                'prix': 500
            },
            {
                'titre': 'Soul Makossa',
                'artiste': 'Manu Dibango',
                'genre': 'Makossa',
                'langue': 'Instrumental',
                'annee': 1972,
                'duree_sec': 320,
                'prix': 500
            },
            {
                'titre': 'Hein Père',
                'artiste': 'Stanley Enow',
                'genre': 'Hip-hop 237',
                'langue': 'Camfranglais',
                'annee': 2013,
                'duree_sec': 230,
                'prix': 500
            }
        ]
        
        musiques = []
        for data in musiques_data:
            musique = Musique(**data)
            db.session.add(musique)
            musiques.append(musique)
        
        db.session.commit()
        for musique in musiques:
            db.session.refresh(musique)
        return musiques


@pytest.fixture
def sample_musique(app):
    """Créer une musique de test"""
    with app.app_context():
        musique = Musique(
            titre='Musique Test',
            artiste='Artiste Test',
            genre='Afrobeat',
            langue='Français',
            annee=2023,
            prix=500,
            note_moyenne=4.0
        )
        db.session.add(musique)
        db.session.commit()
        return musique


@pytest.fixture
def interactions(app, user, films, musiques):
    """Créer des interactions de test"""
    with app.app_context():
        interactions = []
        
        # Interactions films
        for film in films[:2]:
            inter = Interaction(
                user_id=user.id,
                content_type='film',
                content_id=film.id,
                action='vue_complete',
                rating=4
            )
            db.session.add(inter)
            interactions.append(inter)
        
        # Interactions musiques
        for musique in musiques[:2]:
            inter = Interaction(
                user_id=user.id,
                content_type='musique',
                content_id=musique.id,
                action='favori'
            )
            db.session.add(inter)
            interactions.append(inter)
        
        db.session.commit()
        return interactions


@pytest.fixture
def logged_in_client(app, client, user):
    """Client connecté pour les tests authentifiés"""
    with app.app_context():
        client.post('/auth/login', data={
            'email': 'test@example.cm',
            'password': 'password123'
        })
        return client

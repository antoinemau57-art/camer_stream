"""
Tests des modèles CamerStream
"""
import pytest
from app.models import User, Film, Musique, Interaction


class TestUserModel:
    """Tests du modèle User"""
    
    def test_create_user(self, app):
        """Test création d'un utilisateur"""
        with app.app_context():
            from app import db
            user = User(nom='Test', email='test@test.cm', ville='Douala')
            user.set_password('password123')
            db.session.add(user)
            db.session.commit()
            
            assert user.id is not None
            assert user.nom == 'Test'
            assert user.solde == 15000  # Solde par défaut
    
    def test_password_hashing(self, app):
        """Test du hashage de mot de passe"""
        with app.app_context():
            user = User(nom='Test', email='test2@test.cm')
            user.set_password('mypassword')
            
            assert user.password_hash != 'mypassword'
            assert user.check_password('mypassword')
            assert not user.check_password('wrongpassword')
    
    def test_can_afford(self, app, sample_user):
        """Test de la vérification du solde"""
        with app.app_context():
            from app.models import User
            user = User.query.get(sample_user.id)
            
            assert user.can_afford(5000)
            assert not user.can_afford(50000)
    
    def test_purchase(self, app, sample_user):
        """Test d'un achat"""
        with app.app_context():
            from app import db
            from app.models import User
            user = User.query.get(sample_user.id)
            initial_solde = user.solde
            
            result = user.purchase(2000)
            db.session.commit()
            
            assert result is True
            assert user.solde == initial_solde - 2000


class TestFilmModel:
    """Tests du modèle Film"""
    
    def test_create_film(self, app):
        """Test création d'un film"""
        with app.app_context():
            from app import db
            film = Film(
                titre='Mon Film',
                genre='Comédie',
                origine='Cameroun',
                prix=2500
            )
            db.session.add(film)
            db.session.commit()
            
            assert film.id is not None
            assert film.titre == 'Mon Film'
    
    def test_update_rating(self, app, sample_film):
        """Test de mise à jour de la note"""
        with app.app_context():
            from app.models import Film
            from app import db
            film = Film.query.get(sample_film.id)
            
            initial_rating = film.note_moyenne
            initial_count = film.nb_notes
            
            film.update_rating(5)
            db.session.commit()
            
            assert film.nb_notes == initial_count + 1
    
    def test_to_dict(self, app, sample_film):
        """Test de la sérialisation"""
        with app.app_context():
            from app.models import Film
            film = Film.query.get(sample_film.id)
            
            data = film.to_dict()
            
            assert 'id' in data
            assert 'titre' in data
            assert 'genre' in data
            assert 'prix' in data


class TestMusiqueModel:
    """Tests du modèle Musique"""
    
    def test_create_musique(self, app):
        """Test création d'une musique"""
        with app.app_context():
            from app import db
            musique = Musique(
                titre='Ma Chanson',
                artiste='Mon Artiste',
                genre='Makossa',
                duree_sec=240
            )
            db.session.add(musique)
            db.session.commit()
            
            assert musique.id is not None
            assert musique.get_duree_formatted() == '4:00'


class TestInteractionModel:
    """Tests du modèle Interaction"""
    
    def test_create_interaction(self, app, sample_user, sample_film):
        """Test création d'une interaction"""
        with app.app_context():
            from app import db
            from app.models import Interaction
            
            interaction = Interaction(
                user_id=sample_user.id,
                content_type='film',
                content_id=sample_film.id,
                action='achat',
                rating=5
            )
            db.session.add(interaction)
            db.session.commit()
            
            assert interaction.id is not None
            assert interaction.action == 'achat'

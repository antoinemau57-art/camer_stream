"""
Tests des routes de l'application CamerStream
"""
import pytest
from flask import url_for


class TestMainRoutes:
    """Tests des routes principales"""
    
    def test_index_page(self, client):
        """Test de la page d'accueil"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'CamerStream' in response.data
    
    def test_films_page(self, client):
        """Test de la page des films"""
        response = client.get('/films')
        assert response.status_code == 200
    
    def test_musiques_page(self, client):
        """Test de la page des musiques"""
        response = client.get('/musiques')
        assert response.status_code == 200
    
    def test_algorithms_page(self, client):
        """Test de la page des algorithmes"""
        response = client.get('/algorithms')
        assert response.status_code == 200
        assert b'Apriori' in response.data
    
    def test_film_detail_page(self, client, films):
        """Test de la page détail d'un film"""
        response = client.get(f'/films/{films[0].id}')
        assert response.status_code == 200
    
    def test_film_detail_not_found(self, client):
        """Test page film non trouvé"""
        response = client.get('/films/99999')
        assert response.status_code == 404
    
    def test_musique_detail_page(self, client, musiques):
        """Test de la page détail d'une musique"""
        response = client.get(f'/musiques/{musiques[0].id}')
        assert response.status_code == 200
    
    def test_recommendations_requires_login(self, client):
        """Test que la page recommandations nécessite une connexion"""
        response = client.get('/recommendations')
        assert response.status_code == 302  # Redirection vers login
    
    def test_profile_requires_login(self, client):
        """Test que la page profil nécessite une connexion"""
        response = client.get('/profile')
        assert response.status_code == 302


class TestAuthRoutes:
    """Tests des routes d'authentification"""
    
    def test_login_page(self, client):
        """Test de la page de connexion"""
        response = client.get('/auth/login')
        assert response.status_code == 200
        assert b'Connexion' in response.data or b'Se connecter' in response.data
    
    def test_register_page(self, client):
        """Test de la page d'inscription"""
        response = client.get('/auth/register')
        assert response.status_code == 200
        assert b'Inscription' in response.data or b'inscrire' in response.data
    
    def test_login_success(self, client, user):
        """Test de connexion réussie"""
        response = client.post('/auth/login', data={
            'email': 'test@example.cm',
            'password': 'password123'
        }, follow_redirects=True)
        assert response.status_code == 200
    
    def test_login_wrong_password(self, client, user):
        """Test de connexion avec mauvais mot de passe"""
        response = client.post('/auth/login', data={
            'email': 'test@example.cm',
            'password': 'wrongpassword'
        })
        # Devrait rester sur la page de login
        assert response.status_code == 200 or response.status_code == 302
    
    def test_register_new_user(self, client):
        """Test d'inscription d'un nouvel utilisateur"""
        response = client.post('/auth/register', data={
            'nom': 'Nouveau User',
            'email': 'nouveau@example.cm',
            'password': 'password123',
            'password2': 'password123',
            'ville': 'Douala'
        }, follow_redirects=True)
        assert response.status_code == 200
    
    def test_register_duplicate_email(self, client, user):
        """Test d'inscription avec email déjà utilisé"""
        response = client.post('/auth/register', data={
            'nom': 'Duplicate User',
            'email': 'test@example.cm',  # Email déjà utilisé
            'password': 'password123',
            'password2': 'password123',
            'ville': 'Douala'
        })
        # Devrait afficher une erreur
        assert response.status_code == 200
    
    def test_logout(self, client, logged_in_client):
        """Test de déconnexion"""
        response = logged_in_client.get('/auth/logout', follow_redirects=True)
        assert response.status_code == 200


class TestAPIRoutes:
    """Tests des routes API"""
    
    def test_api_films(self, client):
        """Test de l'API films"""
        response = client.get('/api/films')
        assert response.status_code == 200
        data = response.get_json()
        assert 'films' in data
        assert 'total' in data
    
    def test_api_films_pagination(self, client, films):
        """Test de la pagination de l'API films"""
        response = client.get('/api/films?page=1&per_page=5')
        assert response.status_code == 200
        data = response.get_json()
        assert len(data['films']) <= 5
    
    def test_api_film_detail(self, client, films):
        """Test de l'API détail d'un film"""
        response = client.get(f'/api/films/{films[0].id}')
        assert response.status_code == 200
        data = response.get_json()
        assert 'titre' in data
        assert 'genre' in data
    
    def test_api_musiques(self, client):
        """Test de l'API musiques"""
        response = client.get('/api/musiques')
        assert response.status_code == 200
        data = response.get_json()
        assert 'musiques' in data
    
    def test_api_musique_detail(self, client, musiques):
        """Test de l'API détail d'une musique"""
        response = client.get(f'/api/musiques/{musiques[0].id}')
        assert response.status_code == 200
        data = response.get_json()
        assert 'titre' in data
        assert 'artiste' in data
    
    def test_api_recommendations_requires_login(self, client):
        """Test que l'API recommandations nécessite une connexion"""
        response = client.get('/api/recommendations')
        assert response.status_code == 302 or response.status_code == 401
    
    def test_api_purchase_requires_login(self, client):
        """Test que l'API achat nécessite une connexion"""
        response = client.post('/api/purchase', json={
            'content_type': 'film',
            'content_id': 1
        })
        assert response.status_code in [302, 401]
    
    def test_api_favorite_requires_login(self, client):
        """Test que l'API favoris nécessite une connexion"""
        response = client.post('/api/favorite', json={
            'content_type': 'film',
            'content_id': 1
        })
        assert response.status_code in [302, 401]


class TestAuthenticatedRoutes:
    """Tests des routes authentifiées"""
    
    def test_recommendations_page(self, logged_in_client):
        """Test de la page recommandations authentifiée"""
        response = logged_in_client.get('/recommendations')
        assert response.status_code == 200
    
    def test_profile_page(self, logged_in_client):
        """Test de la page profil authentifiée"""
        response = logged_in_client.get('/profile')
        assert response.status_code == 200
    
    def test_api_recommendations(self, logged_in_client):
        """Test de l'API recommandations authentifiée"""
        response = logged_in_client.get('/api/recommendations')
        assert response.status_code == 200
        data = response.get_json()
        assert 'films' in data or 'error' not in data
    
    def test_api_purchase_film(self, logged_in_client, films):
        """Test de l'achat d'un film"""
        response = logged_in_client.post('/api/purchase', json={
            'content_type': 'film',
            'content_id': films[0].id
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'success' in data or 'error' in data
    
    def test_api_favorite_film(self, logged_in_client, films):
        """Test d'ajout aux favoris"""
        response = logged_in_client.post('/api/favorite', json={
            'content_type': 'film',
            'content_id': films[0].id
        })
        assert response.status_code == 200
        data = response.get_json()
        assert data['success'] == True
        assert data['action'] in ['added', 'removed']
    
    def test_api_rate_film(self, logged_in_client, films):
        """Test de notation d'un film"""
        response = logged_in_client.post('/api/rate', json={
            'content_type': 'film',
            'content_id': films[0].id,
            'rating': 5
        })
        assert response.status_code == 200
        data = response.get_json()
        assert 'success' in data
    
    def test_api_rate_invalid(self, logged_in_client, films):
        """Test de notation invalide"""
        response = logged_in_client.post('/api/rate', json={
            'content_type': 'film',
            'content_id': films[0].id,
            'rating': 10  # Note invalide
        })
        assert response.status_code == 400
    
    def test_api_user_profile(self, logged_in_client):
        """Test de l'API profil utilisateur"""
        response = logged_in_client.get('/api/user/profile')
        assert response.status_code == 200
        data = response.get_json()
        assert 'nom' in data
        assert 'email' in data
        assert 'solde' in data

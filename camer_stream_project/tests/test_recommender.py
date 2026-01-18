"""
Tests du système de recommandation CamerStream
"""
import pytest
from app.models import User, Film, Musique, Interaction
from app import db


class TestAprioriEngine:
    """Tests pour l'algorithme Apriori"""
    
    def test_apriori_initialization(self, app):
        """Test de l'initialisation du moteur Apriori"""
        with app.app_context():
            from app.recommender import AprioriEngine
            engine = AprioriEngine()
            
            assert engine.min_support == 0.05
            assert engine.min_confidence == 0.50
            assert engine.min_lift == 1.5
    
    def test_apriori_get_recommendations_empty(self, app, user):
        """Test des recommandations avec un utilisateur sans interactions"""
        with app.app_context():
            from app.recommender import AprioriEngine
            engine = AprioriEngine()
            
            recommendations = engine.get_recommendations(user.id, n=5)
            
            assert 'films' in recommendations
            assert 'musiques' in recommendations
            assert isinstance(recommendations['films'], list)
            assert isinstance(recommendations['musiques'], list)
    
    def test_apriori_stats(self, app):
        """Test des statistiques Apriori"""
        with app.app_context():
            from app.recommender import AprioriEngine
            engine = AprioriEngine()
            
            stats = engine.get_stats()
            
            assert 'nb_rules' in stats
            assert 'min_support' in stats
            assert 'min_confidence' in stats
            assert 'min_lift' in stats


class TestClusteringEngine:
    """Tests pour l'algorithme K-Means"""
    
    def test_clustering_initialization(self, app):
        """Test de l'initialisation du moteur Clustering"""
        with app.app_context():
            from app.recommender import ClusteringEngine
            engine = ClusteringEngine()
            
            assert engine.n_clusters == 5
            assert engine.random_state == 42
    
    def test_clustering_cluster_names(self, app):
        """Test des noms de clusters prédéfinis"""
        with app.app_context():
            from app.recommender import ClusteringEngine
            engine = ClusteringEngine()
            
            assert 0 in engine.CLUSTER_NAMES
            assert "Cinéphiles Camerounais" in engine.CLUSTER_NAMES.values()
    
    def test_clustering_get_recommendations(self, app, user):
        """Test des recommandations clustering"""
        with app.app_context():
            from app.recommender import ClusteringEngine
            engine = ClusteringEngine()
            
            recommendations = engine.get_recommendations(user.id, n=5)
            
            assert 'films' in recommendations
            assert 'musiques' in recommendations
    
    def test_clustering_stats(self, app):
        """Test des statistiques Clustering"""
        with app.app_context():
            from app.recommender import ClusteringEngine
            engine = ClusteringEngine()
            
            stats = engine.get_stats()
            
            assert 'n_clusters' in stats
            assert 'clusters' in stats
            assert stats['n_clusters'] == 5


class TestContentBasedEngine:
    """Tests pour le filtrage par contenu"""
    
    def test_content_based_initialization(self, app):
        """Test de l'initialisation du moteur Content-Based"""
        with app.app_context():
            from app.recommender import ContentBasedEngine
            engine = ContentBasedEngine()
            
            assert 'genre' in engine.features_films
            assert 'artiste' in engine.features_musiques
    
    def test_content_based_similarity(self, app, films):
        """Test du calcul de similarité entre films"""
        with app.app_context():
            from app.recommender import ContentBasedEngine
            engine = ContentBasedEngine()
            engine.train()
            
            # Similarité d'un film avec lui-même
            similarity = engine.compute_similarity('film', films[0].id, films[0].id)
            assert similarity == 1.0 or similarity > 0.99
    
    def test_content_based_get_similar_films(self, app, films):
        """Test de la recherche de films similaires"""
        with app.app_context():
            from app.recommender import ContentBasedEngine
            engine = ContentBasedEngine()
            engine.train()
            
            similar = engine.get_similar_films(films[0].id, n=3)
            
            assert isinstance(similar, list)
            for item in similar:
                assert 'content' in item
                assert 'score' in item
    
    def test_content_based_stats(self, app):
        """Test des statistiques Content-Based"""
        with app.app_context():
            from app.recommender import ContentBasedEngine
            engine = ContentBasedEngine()
            
            stats = engine.get_stats()
            
            assert 'features_films' in stats
            assert 'features_musiques' in stats


class TestHybridRecommender:
    """Tests pour le système hybride"""
    
    def test_hybrid_initialization(self, app):
        """Test de l'initialisation du moteur hybride"""
        with app.app_context():
            from app.recommender import HybridRecommender
            recommender = HybridRecommender()
            
            assert recommender.weight_apriori == 0.40
            assert recommender.weight_content == 0.35
            assert recommender.weight_clustering == 0.25
            
            # Vérifier que la somme des poids = 1
            total = recommender.weight_apriori + recommender.weight_content + recommender.weight_clustering
            assert total == 1.0
    
    def test_hybrid_get_recommendations(self, app, user):
        """Test des recommandations hybrides"""
        with app.app_context():
            from app.recommender import HybridRecommender
            recommender = HybridRecommender()
            
            recommendations = recommender.get_recommendations(user.id, n=5)
            
            assert 'films' in recommendations
            assert 'musiques' in recommendations
            assert isinstance(recommendations['films'], list)
            assert isinstance(recommendations['musiques'], list)
    
    def test_hybrid_recommendation_structure(self, app, user, films, interactions):
        """Test de la structure des recommandations"""
        with app.app_context():
            from app.recommender import HybridRecommender
            recommender = HybridRecommender()
            
            recommendations = recommender.get_recommendations(user.id, n=5)
            
            # Si des recommandations sont générées
            if recommendations['films']:
                rec = recommendations['films'][0]
                assert 'content' in rec
                assert 'score' in rec
                assert 'reason' in rec
    
    def test_hybrid_stats(self, app):
        """Test des statistiques globales"""
        with app.app_context():
            from app.recommender import HybridRecommender
            recommender = HybridRecommender()
            
            stats = recommender.get_stats()
            
            assert 'weights' in stats
            assert 'apriori' in stats
            assert 'clustering' in stats
            assert 'content_based' in stats


class TestRecommendationQuality:
    """Tests de qualité des recommandations"""
    
    def test_no_duplicate_recommendations(self, app, user, interactions):
        """Vérifier qu'il n'y a pas de doublons dans les recommandations"""
        with app.app_context():
            from app.recommender import HybridRecommender
            recommender = HybridRecommender()
            
            recommendations = recommender.get_recommendations(user.id, n=10)
            
            # Vérifier les doublons pour les films
            film_ids = [r['content']['id'] for r in recommendations['films']]
            assert len(film_ids) == len(set(film_ids))
            
            # Vérifier les doublons pour les musiques
            musique_ids = [r['content']['id'] for r in recommendations['musiques']]
            assert len(musique_ids) == len(set(musique_ids))
    
    def test_scores_in_valid_range(self, app, user, interactions):
        """Vérifier que les scores sont dans une plage valide"""
        with app.app_context():
            from app.recommender import HybridRecommender
            recommender = HybridRecommender()
            
            recommendations = recommender.get_recommendations(user.id, n=10)
            
            for rec in recommendations['films'] + recommendations['musiques']:
                assert 0 <= rec['score'] <= 1, f"Score hors plage: {rec['score']}"
    
    def test_recommendations_sorted_by_score(self, app, user, interactions):
        """Vérifier que les recommandations sont triées par score décroissant"""
        with app.app_context():
            from app.recommender import HybridRecommender
            recommender = HybridRecommender()
            
            recommendations = recommender.get_recommendations(user.id, n=10)
            
            # Vérifier le tri des films
            film_scores = [r['score'] for r in recommendations['films']]
            assert film_scores == sorted(film_scores, reverse=True)
            
            # Vérifier le tri des musiques
            musique_scores = [r['score'] for r in recommendations['musiques']]
            assert musique_scores == sorted(musique_scores, reverse=True)

"""
Configuration de l'application CamerStream
"""
import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Configuration de base"""
    
    # Clé secrète pour les sessions
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'camer-stream-secret-key-change-in-production'
    
    # Configuration SQLAlchemy
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'camer_stream.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Configuration Flask-Login
    REMEMBER_COOKIE_DURATION = timedelta(days=7)
    
    # Configuration de l'application
    APP_NAME = 'CamerStream'
    APP_VERSION = '1.0.0'
    
    # Configuration du système de recommandation
    RECOMMENDER_CONFIG = {
        # Pondération des algorithmes
        'weights': {
            'apriori': 0.40,
            'content_based': 0.35,
            'clustering': 0.25
        },
        
        # Paramètres Apriori
        'apriori': {
            'min_support': 0.05,      # Support minimum 5%
            'min_confidence': 0.50,    # Confiance minimum 50%
            'min_lift': 1.5            # Lift minimum 1.5
        },
        
        # Paramètres K-Means
        'kmeans': {
            'n_clusters': 5,           # Nombre de clusters
            'random_state': 42,
            'max_iter': 300
        },
        
        # Paramètres Content-Based
        'content_based': {
            'features_films': ['genre', 'origine', 'langue', 'annee', 'realisateur'],
            'features_musiques': ['genre', 'langue', 'annee', 'artiste']
        },
        
        # Nombre de recommandations à générer
        'n_recommendations': 10
    }
    
    # Pondération des actions utilisateur
    ACTION_WEIGHTS = {
        'achat': 5,
        'vue_complete': 4,
        'favori': 4,
        'note': 3,
        'partage': 3,
        'vue_partielle': 2,
        'clic': 1
    }
    
    # Genres disponibles
    GENRES_FILMS = [
        'Comédie', 'Drame', 'Action', 'Romance', 
        'Thriller', 'Documentaire', 'Historique'
    ]
    
    GENRES_MUSIQUES = [
        'Makossa', 'Bikutsi', 'Afrobeat', 'Hip-hop 237',
        'Variété', 'Gospel', 'Bend-skin', 'Assiko', 'RnB'
    ]
    
    # Villes camerounaises
    VILLES = [
        'Douala', 'Yaoundé', 'Bafoussam', 'Bamenda', 
        'Garoua', 'Maroua', 'Buea', 'Limbé', 'Kribi', 'Ebolowa'
    ]
    
    # Langues
    LANGUES = [
        'Français', 'Anglais', 'Ewondo', 'Douala', 
        'Bassa', 'Pidgin', 'Camfranglais', 'Fulfulde'
    ]


class DevelopmentConfig(Config):
    """Configuration de développement"""
    DEBUG = True
    SQLALCHEMY_ECHO = True


class TestingConfig(Config):
    """Configuration de test"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


class ProductionConfig(Config):
    """Configuration de production"""
    DEBUG = False
    
    # En production, utiliser une vraie clé secrète
    SECRET_KEY = os.environ.get('SECRET_KEY')
    
    # PostgreSQL en production
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')


# Dictionnaire de configuration
config = {
    'development': DevelopmentConfig,
    'testing': TestingConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}

"""
Moteur de Recommandation CamerStream
Système hybride combinant Apriori, K-Means et Content-Based
"""
from app.recommender.hybrid import HybridRecommender
from app.recommender.apriori_engine import AprioriEngine
from app.recommender.clustering import ClusteringEngine
from app.recommender.content_based import ContentBasedEngine

__all__ = [
    'HybridRecommender',
    'AprioriEngine', 
    'ClusteringEngine',
    'ContentBasedEngine'
]

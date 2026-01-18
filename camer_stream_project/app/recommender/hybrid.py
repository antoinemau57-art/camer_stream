"""
Moteur de Recommandation Hybride
Fusion des algorithmes Apriori, K-Means et Content-Based

Ce module combine les trois approches avec une pondération configurable
pour générer des recommandations personnalisées optimales.
"""
from collections import defaultdict
from flask import current_app
from app.recommender.apriori_engine import AprioriEngine
from app.recommender.clustering import ClusteringEngine
from app.recommender.content_based import ContentBasedEngine
from app.models import Film, Musique


class HybridRecommender:
    """
    Système de recommandation hybride
    
    Formule de fusion (Option B):
    Score_Final = (Apriori × 0.40) + (Content-Based × 0.35) + (Clustering × 0.25)
    
    Cette pondération a été choisie car:
    - Apriori (40%): Les patterns de co-consommation sont très prédictifs
    - Content-Based (35%): Assure une cohérence thématique
    - Clustering (25%): Permet la découverte de nouveaux contenus
    """
    
    def __init__(self):
        """Initialiser les trois moteurs"""
        config = current_app.config.get('RECOMMENDER_CONFIG', {})
        weights = config.get('weights', {})
        
        self.weight_apriori = weights.get('apriori', 0.40)
        self.weight_content = weights.get('content_based', 0.35)
        self.weight_clustering = weights.get('clustering', 0.25)
        
        self.n_recommendations = config.get('n_recommendations', 10)
        
        # Initialiser les moteurs
        self._apriori = None
        self._clustering = None
        self._content_based = None
    
    @property
    def apriori(self):
        """Lazy loading du moteur Apriori"""
        if self._apriori is None:
            self._apriori = AprioriEngine()
        return self._apriori
    
    @property
    def clustering(self):
        """Lazy loading du moteur Clustering"""
        if self._clustering is None:
            self._clustering = ClusteringEngine()
        return self._clustering
    
    @property
    def content_based(self):
        """Lazy loading du moteur Content-Based"""
        if self._content_based is None:
            self._content_based = ContentBasedEngine()
        return self._content_based
    
    def get_recommendations(self, user_id, n=None):
        """
        Obtenir des recommandations hybrides
        
        Processus:
        1. Récupérer les recommandations de chaque algorithme
        2. Fusionner les scores avec pondération
        3. Trier par score décroissant
        4. Retourner les top N
        
        Args:
            user_id: ID de l'utilisateur
            n: nombre de recommandations (défaut: config)
        
        Returns:
            dict: {
                'films': [{'content': {...}, 'score': float, 'reason': str, 'algorithms': [...]}],
                'musiques': [...]
            }
        """
        if n is None:
            n = self.n_recommendations
        
        # Récupérer les recommandations de chaque algorithme
        try:
            apriori_recs = self.apriori.get_recommendations(user_id, n=n*2)
        except Exception as e:
            current_app.logger.error(f"Erreur Apriori: {e}")
            apriori_recs = {'films': [], 'musiques': []}
        
        try:
            content_recs = self.content_based.get_recommendations(user_id, n=n*2)
        except Exception as e:
            current_app.logger.error(f"Erreur Content-Based: {e}")
            content_recs = {'films': [], 'musiques': []}
        
        try:
            clustering_recs = self.clustering.get_recommendations(user_id, n=n*2)
        except Exception as e:
            current_app.logger.error(f"Erreur Clustering: {e}")
            clustering_recs = {'films': [], 'musiques': []}
        
        # Fusionner les scores pour les films
        films_scores = self._merge_scores(
            apriori_recs.get('films', []),
            content_recs.get('films', []),
            clustering_recs.get('films', []),
            'film'
        )
        
        # Fusionner les scores pour les musiques
        musiques_scores = self._merge_scores(
            apriori_recs.get('musiques', []),
            content_recs.get('musiques', []),
            clustering_recs.get('musiques', []),
            'musique'
        )
        
        return {
            'films': films_scores[:n],
            'musiques': musiques_scores[:n]
        }
    
    def _merge_scores(self, apriori_list, content_list, clustering_list, content_type):
        """
        Fusionner les scores des trois algorithmes
        
        Args:
            apriori_list: recommandations Apriori
            content_list: recommandations Content-Based
            clustering_list: recommandations Clustering
            content_type: 'film' ou 'musique'
        
        Returns:
            list: recommandations fusionnées et triées
        """
        merged = defaultdict(lambda: {
            'apriori_score': 0,
            'content_score': 0,
            'clustering_score': 0,
            'reasons': [],
            'algorithms': [],
            'content': None
        })
        
        # Ajouter les scores Apriori
        for rec in apriori_list:
            content_id = rec['content']['id']
            merged[content_id]['apriori_score'] = rec['score']
            merged[content_id]['reasons'].append(rec['reason'])
            merged[content_id]['algorithms'].append('Apriori')
            merged[content_id]['content'] = rec['content']
        
        # Ajouter les scores Content-Based
        for rec in content_list:
            content_id = rec['content']['id']
            merged[content_id]['content_score'] = rec['score']
            if rec['reason'] not in merged[content_id]['reasons']:
                merged[content_id]['reasons'].append(rec['reason'])
            if 'Content-Based' not in merged[content_id]['algorithms']:
                merged[content_id]['algorithms'].append('Content-Based')
            if merged[content_id]['content'] is None:
                merged[content_id]['content'] = rec['content']
        
        # Ajouter les scores Clustering
        for rec in clustering_list:
            content_id = rec['content']['id']
            merged[content_id]['clustering_score'] = rec['score']
            if rec['reason'] not in merged[content_id]['reasons']:
                merged[content_id]['reasons'].append(rec['reason'])
            if 'Clustering' not in merged[content_id]['algorithms']:
                merged[content_id]['algorithms'].append('Clustering')
            if merged[content_id]['content'] is None:
                merged[content_id]['content'] = rec['content']
        
        # Calculer le score final pondéré
        results = []
        for content_id, data in merged.items():
            if data['content'] is None:
                continue
            
            final_score = (
                data['apriori_score'] * self.weight_apriori +
                data['content_score'] * self.weight_content +
                data['clustering_score'] * self.weight_clustering
            )
            
            # Déterminer la raison principale
            if data['apriori_score'] >= max(data['content_score'], data['clustering_score']):
                main_reason = data['reasons'][0] if data['reasons'] else "Recommandé pour vous"
            elif data['content_score'] >= data['clustering_score']:
                main_reason = next((r for r in data['reasons'] if 'similaire' in r.lower() or 'style' in r.lower()), 
                                   data['reasons'][0] if data['reasons'] else "Contenu similaire")
            else:
                main_reason = next((r for r in data['reasons'] if 'cluster' in r.lower() or 'tendance' in r.lower()),
                                   data['reasons'][0] if data['reasons'] else "Tendance")
            
            results.append({
                'content': data['content'],
                'score': round(final_score, 3),
                'reason': main_reason,
                'algorithms': data['algorithms'],
                'scores_detail': {
                    'apriori': round(data['apriori_score'], 3),
                    'content_based': round(data['content_score'], 3),
                    'clustering': round(data['clustering_score'], 3)
                }
            })
        
        # Trier par score décroissant
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return results
    
    def get_apriori_recommendations(self, user_id, n=10):
        """Obtenir uniquement les recommandations Apriori"""
        return self.apriori.get_recommendations(user_id, n)
    
    def get_content_based_recommendations(self, user_id, n=10):
        """Obtenir uniquement les recommandations Content-Based"""
        return self.content_based.get_recommendations(user_id, n)
    
    def get_clustering_recommendations(self, user_id, n=10):
        """Obtenir uniquement les recommandations Clustering"""
        return self.clustering.get_recommendations(user_id, n)
    
    def explain_recommendation(self, user_id, content_type, content_id):
        """
        Expliquer pourquoi un contenu est recommandé
        
        Args:
            user_id: ID de l'utilisateur
            content_type: 'film' ou 'musique'
            content_id: ID du contenu
        
        Returns:
            dict: explication détaillée
        """
        explanation = {
            'content_type': content_type,
            'content_id': content_id,
            'algorithms': []
        }
        
        # Score Apriori
        apriori_recs = self.apriori.get_recommendations(user_id, n=50)
        recs_list = apriori_recs.get(f'{content_type}s', [])
        apriori_match = next((r for r in recs_list if r['content']['id'] == content_id), None)
        if apriori_match:
            explanation['algorithms'].append({
                'name': 'Apriori',
                'score': apriori_match['score'],
                'weight': self.weight_apriori,
                'weighted_score': apriori_match['score'] * self.weight_apriori,
                'reason': apriori_match['reason']
            })
        
        # Score Content-Based
        content_recs = self.content_based.get_recommendations(user_id, n=50)
        recs_list = content_recs.get(f'{content_type}s', [])
        content_match = next((r for r in recs_list if r['content']['id'] == content_id), None)
        if content_match:
            explanation['algorithms'].append({
                'name': 'Content-Based',
                'score': content_match['score'],
                'weight': self.weight_content,
                'weighted_score': content_match['score'] * self.weight_content,
                'reason': content_match['reason']
            })
        
        # Score Clustering
        clustering_recs = self.clustering.get_recommendations(user_id, n=50)
        recs_list = clustering_recs.get(f'{content_type}s', [])
        clustering_match = next((r for r in recs_list if r['content']['id'] == content_id), None)
        if clustering_match:
            explanation['algorithms'].append({
                'name': 'Clustering',
                'score': clustering_match['score'],
                'weight': self.weight_clustering,
                'weighted_score': clustering_match['score'] * self.weight_clustering,
                'reason': clustering_match['reason']
            })
        
        # Score final
        total_score = sum(a['weighted_score'] for a in explanation['algorithms'])
        explanation['final_score'] = round(total_score, 3)
        
        return explanation
    
    def train_all(self):
        """Entraîner tous les moteurs"""
        current_app.logger.info("Entraînement des moteurs de recommandation...")
        
        try:
            self.apriori.train()
        except Exception as e:
            current_app.logger.error(f"Erreur entraînement Apriori: {e}")
        
        try:
            self.clustering.train()
        except Exception as e:
            current_app.logger.error(f"Erreur entraînement Clustering: {e}")
        
        try:
            self.content_based.train()
        except Exception as e:
            current_app.logger.error(f"Erreur entraînement Content-Based: {e}")
        
        current_app.logger.info("Entraînement terminé")
    
    def get_stats(self):
        """Obtenir les statistiques de tous les moteurs"""
        return {
            'weights': {
                'apriori': self.weight_apriori,
                'content_based': self.weight_content,
                'clustering': self.weight_clustering
            },
            'apriori': self.apriori.get_stats(),
            'clustering': self.clustering.get_stats(),
            'content_based': self.content_based.get_stats()
        }

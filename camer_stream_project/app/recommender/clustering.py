"""
Moteur de Clustering Utilisateurs (K-Means)
Basé sur le cours de Data Mining - M. Mohamed NEMICHE

Ce module implémente l'algorithme K-Means pour segmenter les utilisateurs
en groupes homogènes et recommander ce que les "voisins" ont aimé.
"""
import numpy as np
import pandas as pd
from collections import defaultdict
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from flask import current_app
from app import db
from app.models import User, Interaction, Film, Musique, UserCluster


class ClusteringEngine:
    """
    Moteur de recommandation basé sur le clustering K-Means
    
    Principe (selon le cours):
    1. Représenter chaque utilisateur par un vecteur de caractéristiques
    2. Appliquer K-Means pour regrouper les utilisateurs similaires
    3. Recommander à un utilisateur ce que son cluster a aimé
    
    Objectifs du clustering:
    - Maximiser la distance inter-cluster (séparation)
    - Minimiser la distance intra-cluster (cohésion)
    """
    
    # Noms des clusters prédéfinis
    CLUSTER_NAMES = {
        0: "Cinéphiles Camerounais",
        1: "Fans d'Afrobeat",
        2: "Mélomanes Makossa",
        3: "Cinéphiles Internationaux",
        4: "Découvreurs"
    }
    
    CLUSTER_DESCRIPTIONS = {
        0: "Amateurs de films camerounais, comédies et drames sociaux locaux",
        1: "Passionnés de musique Afrobeat moderne et Hip-hop 237",
        2: "Préférence pour la musique traditionnelle : Makossa, Bikutsi",
        3: "Goûts éclectiques, consommation de films internationaux",
        4: "Nouveaux utilisateurs avec comportement exploratoire"
    }
    
    def __init__(self):
        """Initialiser avec les paramètres de configuration"""
        config = current_app.config.get('RECOMMENDER_CONFIG', {})
        kmeans_config = config.get('kmeans', {})
        
        self.n_clusters = kmeans_config.get('n_clusters', 5)
        self.random_state = kmeans_config.get('random_state', 42)
        self.max_iter = kmeans_config.get('max_iter', 300)
        
        self._model = None
        self._scaler = StandardScaler()
        self._feature_names = None
    
    def _get_user_features(self, user_id):
        """
        Créer le vecteur de caractéristiques d'un utilisateur
        
        Caractéristiques:
        - Distribution des genres consommés (films)
        - Distribution des genres musicaux
        - Proportion contenus camerounais vs internationaux
        - Fréquence d'utilisation
        - Note moyenne donnée
        
        Args:
            user_id: ID de l'utilisateur
        
        Returns:
            dict: caractéristiques de l'utilisateur
        """
        interactions = Interaction.query.filter_by(user_id=user_id).all()
        
        if not interactions:
            return None
        
        # Initialiser les compteurs
        genre_films = defaultdict(int)
        genre_musiques = defaultdict(int)
        camerounais_count = 0
        international_count = 0
        ratings = []
        
        for inter in interactions:
            if inter.content_type == 'film':
                film = Film.query.get(inter.content_id)
                if film:
                    genre_films[film.genre] += 1
                    if 'Cameroun' in (film.origine or ''):
                        camerounais_count += 1
                    else:
                        international_count += 1
            else:
                musique = Musique.query.get(inter.content_id)
                if musique:
                    genre_musiques[musique.genre] += 1
            
            if inter.rating:
                ratings.append(inter.rating)
        
        # Construire le vecteur de caractéristiques
        total_content = camerounais_count + international_count
        
        features = {
            # Genres de films (normalisés)
            'film_comedie': genre_films.get('Comédie', 0),
            'film_drame': genre_films.get('Drame', 0),
            'film_action': genre_films.get('Action', 0),
            'film_romance': genre_films.get('Romance', 0),
            
            # Genres de musique (normalisés)
            'musique_afrobeat': genre_musiques.get('Afrobeat', 0),
            'musique_makossa': genre_musiques.get('Makossa', 0),
            'musique_bikutsi': genre_musiques.get('Bikutsi', 0),
            'musique_hiphop': genre_musiques.get('Hip-hop 237', 0),
            'musique_variete': genre_musiques.get('Variété', 0),
            
            # Proportion camerounais
            'ratio_camerounais': camerounais_count / total_content if total_content > 0 else 0.5,
            
            # Activité
            'nb_interactions': len(interactions),
            
            # Note moyenne
            'note_moyenne': np.mean(ratings) if ratings else 3.0
        }
        
        return features
    
    def _build_user_matrix(self):
        """
        Construire la matrice utilisateurs × caractéristiques
        
        Returns:
            tuple: (user_ids, feature_matrix, feature_names)
        """
        users = User.query.all()
        
        user_ids = []
        features_list = []
        
        for user in users:
            features = self._get_user_features(user.id)
            if features:
                user_ids.append(user.id)
                features_list.append(features)
        
        if not features_list:
            return None, None, None
        
        # Convertir en DataFrame
        df = pd.DataFrame(features_list)
        self._feature_names = df.columns.tolist()
        
        return user_ids, df.values, self._feature_names
    
    def train(self):
        """
        Entraîner le modèle K-Means
        
        Étapes (selon le cours):
        1. Standardiser les données (important pour K-Means)
        2. Appliquer K-Means
        3. Assigner les clusters aux utilisateurs
        """
        user_ids, X, feature_names = self._build_user_matrix()
        
        if X is None or len(X) < self.n_clusters:
            current_app.logger.warning("Pas assez d'utilisateurs pour le clustering")
            return
        
        # Standardisation (recommandé par le cours)
        X_scaled = self._scaler.fit_transform(X)
        
        # K-Means
        self._model = KMeans(
            n_clusters=self.n_clusters,
            random_state=self.random_state,
            max_iter=self.max_iter,
            n_init=10
        )
        
        clusters = self._model.fit_predict(X_scaled)
        
        # Assigner les clusters aux utilisateurs
        for user_id, cluster_id in zip(user_ids, clusters):
            user = User.query.get(user_id)
            if user:
                user.cluster_id = int(cluster_id)
        
        db.session.commit()
        
        # Mettre à jour les informations des clusters
        self._update_cluster_info(clusters, user_ids)
        
        current_app.logger.info(f"Clustering: {len(user_ids)} utilisateurs en {self.n_clusters} clusters")
    
    def _update_cluster_info(self, clusters, user_ids):
        """Mettre à jour les informations des clusters en base"""
        cluster_counts = defaultdict(int)
        for c in clusters:
            cluster_counts[c] += 1
        
        for cluster_id in range(self.n_clusters):
            cluster_info = UserCluster.query.filter_by(cluster_id=cluster_id).first()
            
            if not cluster_info:
                cluster_info = UserCluster(
                    cluster_id=cluster_id,
                    name=self.CLUSTER_NAMES.get(cluster_id, f"Cluster {cluster_id}"),
                    description=self.CLUSTER_DESCRIPTIONS.get(cluster_id, "")
                )
                db.session.add(cluster_info)
            
            cluster_info.nb_users = cluster_counts[cluster_id]
        
        db.session.commit()
    
    def predict_cluster(self, user_id):
        """
        Prédire le cluster d'un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
        
        Returns:
            int: ID du cluster
        """
        if self._model is None:
            self.train()
        
        if self._model is None:
            return 0
        
        features = self._get_user_features(user_id)
        if not features:
            return 0
        
        # Convertir en vecteur
        X = np.array([[features.get(f, 0) for f in self._feature_names]])
        X_scaled = self._scaler.transform(X)
        
        return int(self._model.predict(X_scaled)[0])
    
    def get_recommendations(self, user_id, n=10):
        """
        Obtenir des recommandations basées sur le clustering
        
        Principe:
        Recommander à l'utilisateur ce que les autres membres
        de son cluster ont aimé mais qu'il n'a pas encore vu
        
        Args:
            user_id: ID de l'utilisateur
            n: nombre de recommandations
        
        Returns:
            dict: {'films': [...], 'musiques': [...]} avec scores
        """
        user = User.query.get(user_id)
        if not user:
            return {'films': [], 'musiques': []}
        
        cluster_id = user.cluster_id
        
        # Trouver les autres utilisateurs du même cluster
        cluster_users = User.query.filter(
            User.cluster_id == cluster_id,
            User.id != user_id
        ).all()
        
        if not cluster_users:
            return {'films': [], 'musiques': []}
        
        # Contenus de l'utilisateur actuel
        user_items = set()
        for inter in Interaction.query.filter_by(user_id=user_id).all():
            user_items.add(f"{inter.content_type}:{inter.content_id}")
        
        # Compter les contenus populaires dans le cluster
        content_popularity = defaultdict(lambda: {'count': 0, 'total_rating': 0})
        
        for cu in cluster_users:
            for inter in Interaction.query.filter_by(user_id=cu.id).filter(
                Interaction.action.in_(['achat', 'vue_complete', 'favori'])
            ).all():
                key = f"{inter.content_type}:{inter.content_id}"
                if key not in user_items:  # Exclure ce que l'utilisateur a déjà
                    content_popularity[key]['count'] += 1
                    if inter.rating:
                        content_popularity[key]['total_rating'] += inter.rating
        
        # Calculer les scores et trier
        scored_items = []
        for key, data in content_popularity.items():
            # Score = popularité dans le cluster
            score = data['count'] / len(cluster_users)
            scored_items.append((key, score))
        
        scored_items.sort(key=lambda x: x[1], reverse=True)
        
        # Séparer films et musiques
        films_recs = []
        musiques_recs = []
        
        cluster_name = self.CLUSTER_NAMES.get(cluster_id, f"Cluster {cluster_id}")
        
        for item, score in scored_items[:n*2]:  # Prendre plus pour équilibrer
            content_type, content_id = item.split(':')
            content_id = int(content_id)
            
            if content_type == 'film' and len(films_recs) < n:
                film = Film.query.get(content_id)
                if film:
                    films_recs.append({
                        'content': film.to_dict(),
                        'score': score,
                        'reason': f"Populaire chez les {cluster_name}"
                    })
            elif content_type == 'musique' and len(musiques_recs) < n:
                musique = Musique.query.get(content_id)
                if musique:
                    musiques_recs.append({
                        'content': musique.to_dict(),
                        'score': score,
                        'reason': f"Tendance chez les {cluster_name}"
                    })
        
        return {
            'films': films_recs[:n],
            'musiques': musiques_recs[:n]
        }
    
    def get_user_cluster_info(self, user_id):
        """
        Obtenir les informations du cluster d'un utilisateur
        
        Args:
            user_id: ID de l'utilisateur
        
        Returns:
            dict: informations du cluster
        """
        user = User.query.get(user_id)
        if not user:
            return None
        
        cluster_id = user.cluster_id
        cluster_info = UserCluster.query.filter_by(cluster_id=cluster_id).first()
        
        if cluster_info:
            return cluster_info.to_dict()
        
        return {
            'cluster_id': cluster_id,
            'name': self.CLUSTER_NAMES.get(cluster_id, f"Cluster {cluster_id}"),
            'description': self.CLUSTER_DESCRIPTIONS.get(cluster_id, "")
        }
    
    def get_stats(self):
        """Obtenir les statistiques du clustering"""
        clusters = []
        for i in range(self.n_clusters):
            count = User.query.filter_by(cluster_id=i).count()
            clusters.append({
                'id': i,
                'name': self.CLUSTER_NAMES.get(i, f"Cluster {i}"),
                'nb_users': count
            })
        
        return {
            'n_clusters': self.n_clusters,
            'clusters': clusters,
            'model_trained': self._model is not None
        }
    
    def get_similar_users(self, user_id, n=5):
        """
        Trouver les utilisateurs les plus similaires
        
        Args:
            user_id: ID de l'utilisateur
            n: nombre d'utilisateurs similaires
        
        Returns:
            list: utilisateurs similaires
        """
        user = User.query.get(user_id)
        if not user:
            return []
        
        # Utilisateurs du même cluster
        similar = User.query.filter(
            User.cluster_id == user.cluster_id,
            User.id != user_id
        ).limit(n).all()
        
        return [u.to_dict() for u in similar]

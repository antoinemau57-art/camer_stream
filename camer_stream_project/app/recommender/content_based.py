"""
Moteur de Filtrage par Contenu (Content-Based)
Basé sur le cours de Data Mining - M. Mohamed NEMICHE

Ce module implémente le filtrage par contenu basé sur la similarité cosinus
pour recommander des contenus similaires à ceux appréciés par l'utilisateur.
"""
import numpy as np
import pandas as pd
from collections import defaultdict
from sklearn.preprocessing import OneHotEncoder, MinMaxScaler
from sklearn.metrics.pairwise import cosine_similarity
from flask import current_app
from app import db
from app.models import Film, Musique, Interaction


class ContentBasedEngine:
    """
    Moteur de recommandation basé sur le contenu
    
    Principe (selon le cours):
    - Chaque contenu est représenté par un vecteur de caractéristiques
    - La similarité entre contenus est calculée par la similarité cosinus
    - On recommande des contenus similaires à ceux appréciés
    
    Similarité Cosinus:
    cos(θ) = (A · B) / (||A|| × ||B||)
    
    Interprétation:
    - 1 = contenus identiques
    - 0 = contenus orthogonaux (indépendants)
    - -1 = contenus opposés
    """
    
    def __init__(self):
        """Initialiser le moteur"""
        config = current_app.config.get('RECOMMENDER_CONFIG', {})
        content_config = config.get('content_based', {})
        
        self.features_films = content_config.get('features_films', 
            ['genre', 'origine', 'langue', 'annee', 'realisateur'])
        self.features_musiques = content_config.get('features_musiques',
            ['genre', 'langue', 'annee', 'artiste'])
        
        self._films_matrix = None
        self._films_similarity = None
        self._films_ids = None
        
        self._musiques_matrix = None
        self._musiques_similarity = None
        self._musiques_ids = None
    
    def _vectorize_films(self):
        """
        Créer la matrice de caractéristiques des films
        
        Encodage:
        - Catégoriel (genre, origine, langue, realisateur): One-Hot
        - Numérique (annee): Min-Max Normalization
        
        Returns:
            tuple: (film_ids, feature_matrix)
        """
        films = Film.query.all()
        
        if not films:
            return None, None
        
        # Préparer les données
        data = []
        film_ids = []
        
        for film in films:
            film_ids.append(film.id)
            data.append({
                'genre': film.genre or 'Inconnu',
                'origine': film.origine or 'Inconnu',
                'langue': (film.langue or 'Français').split('/')[0].strip(),
                'annee': film.annee or 2020,
                'realisateur': film.realisateur or 'Inconnu'
            })
        
        df = pd.DataFrame(data)
        
        # Encodage One-Hot pour les catégories
        categorical_cols = ['genre', 'origine', 'langue', 'realisateur']
        df_encoded = pd.get_dummies(df, columns=categorical_cols)
        
        # Normalisation de l'année
        if 'annee' in df_encoded.columns:
            scaler = MinMaxScaler()
            df_encoded['annee'] = scaler.fit_transform(df_encoded[['annee']])
        
        return film_ids, df_encoded.values
    
    def _vectorize_musiques(self):
        """
        Créer la matrice de caractéristiques des musiques
        
        Returns:
            tuple: (musique_ids, feature_matrix)
        """
        musiques = Musique.query.all()
        
        if not musiques:
            return None, None
        
        # Préparer les données
        data = []
        musique_ids = []
        
        for musique in musiques:
            musique_ids.append(musique.id)
            data.append({
                'genre': musique.genre or 'Inconnu',
                'langue': (musique.langue or 'Français').split('/')[0].strip(),
                'annee': musique.annee or 2020,
                'artiste': musique.artiste or 'Inconnu'
            })
        
        df = pd.DataFrame(data)
        
        # Encodage One-Hot
        categorical_cols = ['genre', 'langue', 'artiste']
        df_encoded = pd.get_dummies(df, columns=categorical_cols)
        
        # Normalisation de l'année
        if 'annee' in df_encoded.columns:
            scaler = MinMaxScaler()
            df_encoded['annee'] = scaler.fit_transform(df_encoded[['annee']])
        
        return musique_ids, df_encoded.values
    
    def _compute_similarity_matrix(self, feature_matrix):
        """
        Calculer la matrice de similarité cosinus
        
        Formule (selon le cours):
        cos(θ) = (A · B) / (||A|| × ||B||)
        
        Args:
            feature_matrix: matrice des caractéristiques
        
        Returns:
            ndarray: matrice de similarité
        """
        return cosine_similarity(feature_matrix)
    
    def train(self):
        """
        Entraîner le moteur Content-Based
        Calcule les matrices de similarité pour films et musiques
        """
        # Films
        self._films_ids, films_matrix = self._vectorize_films()
        if films_matrix is not None:
            self._films_matrix = films_matrix
            self._films_similarity = self._compute_similarity_matrix(films_matrix)
            current_app.logger.info(f"Content-Based: {len(self._films_ids)} films vectorisés")
        
        # Musiques
        self._musiques_ids, musiques_matrix = self._vectorize_musiques()
        if musiques_matrix is not None:
            self._musiques_matrix = musiques_matrix
            self._musiques_similarity = self._compute_similarity_matrix(musiques_matrix)
            current_app.logger.info(f"Content-Based: {len(self._musiques_ids)} musiques vectorisées")
    
    def get_similar_films(self, film_id, n=5):
        """
        Trouver les films similaires à un film donné
        
        Args:
            film_id: ID du film
            n: nombre de films similaires
        
        Returns:
            list: films similaires avec scores
        """
        if self._films_similarity is None:
            self.train()
        
        if self._films_ids is None or film_id not in self._films_ids:
            return []
        
        idx = self._films_ids.index(film_id)
        similarities = self._films_similarity[idx]
        
        # Trier par similarité décroissante (exclure le film lui-même)
        similar_indices = np.argsort(similarities)[::-1][1:n+1]
        
        results = []
        for i in similar_indices:
            similar_film_id = self._films_ids[i]
            film = Film.query.get(similar_film_id)
            if film:
                results.append({
                    'content': film.to_dict(),
                    'score': float(similarities[i]),
                    'reason': f"Similarité: {similarities[i]:.0%}"
                })
        
        return results
    
    def get_similar_musiques(self, musique_id, n=5):
        """
        Trouver les musiques similaires à une musique donnée
        
        Args:
            musique_id: ID de la musique
            n: nombre de musiques similaires
        
        Returns:
            list: musiques similaires avec scores
        """
        if self._musiques_similarity is None:
            self.train()
        
        if self._musiques_ids is None or musique_id not in self._musiques_ids:
            return []
        
        idx = self._musiques_ids.index(musique_id)
        similarities = self._musiques_similarity[idx]
        
        similar_indices = np.argsort(similarities)[::-1][1:n+1]
        
        results = []
        for i in similar_indices:
            similar_musique_id = self._musiques_ids[i]
            musique = Musique.query.get(similar_musique_id)
            if musique:
                results.append({
                    'content': musique.to_dict(),
                    'score': float(similarities[i]),
                    'reason': f"Style similaire ({similarities[i]:.0%})"
                })
        
        return results
    
    def get_recommendations(self, user_id, n=10):
        """
        Obtenir des recommandations basées sur le contenu
        
        Principe:
        1. Récupérer les contenus appréciés par l'utilisateur
        2. Pour chaque contenu, trouver les contenus similaires
        3. Agréger et scorer les recommandations
        
        Args:
            user_id: ID de l'utilisateur
            n: nombre de recommandations
        
        Returns:
            dict: {'films': [...], 'musiques': [...]} avec scores
        """
        if self._films_similarity is None:
            self.train()
        
        # Contenus appréciés par l'utilisateur
        liked_interactions = Interaction.query.filter_by(user_id=user_id).filter(
            Interaction.action.in_(['achat', 'vue_complete', 'favori'])
        ).all()
        
        # Contenus déjà vus
        seen_films = set()
        seen_musiques = set()
        liked_films = []
        liked_musiques = []
        
        for inter in liked_interactions:
            if inter.content_type == 'film':
                seen_films.add(inter.content_id)
                liked_films.append(inter.content_id)
            else:
                seen_musiques.add(inter.content_id)
                liked_musiques.append(inter.content_id)
        
        # Recommandations films
        film_scores = defaultdict(float)
        for film_id in liked_films:
            similar = self.get_similar_films(film_id, n=10)
            for sim in similar:
                sim_id = sim['content']['id']
                if sim_id not in seen_films:
                    film_scores[sim_id] = max(film_scores[sim_id], sim['score'])
        
        # Recommandations musiques
        musique_scores = defaultdict(float)
        for musique_id in liked_musiques:
            similar = self.get_similar_musiques(musique_id, n=10)
            for sim in similar:
                sim_id = sim['content']['id']
                if sim_id not in seen_musiques:
                    musique_scores[sim_id] = max(musique_scores[sim_id], sim['score'])
        
        # Trier et formater
        films_recs = []
        for film_id, score in sorted(film_scores.items(), key=lambda x: x[1], reverse=True)[:n]:
            film = Film.query.get(film_id)
            if film:
                films_recs.append({
                    'content': film.to_dict(),
                    'score': score,
                    'reason': f"Similaire à vos films préférés ({score:.0%})"
                })
        
        musiques_recs = []
        for musique_id, score in sorted(musique_scores.items(), key=lambda x: x[1], reverse=True)[:n]:
            musique = Musique.query.get(musique_id)
            if musique:
                musiques_recs.append({
                    'content': musique.to_dict(),
                    'score': score,
                    'reason': f"Style proche de vos écoutes ({score:.0%})"
                })
        
        return {
            'films': films_recs,
            'musiques': musiques_recs
        }
    
    def compute_similarity(self, content_type, id1, id2):
        """
        Calculer la similarité entre deux contenus
        
        Args:
            content_type: 'film' ou 'musique'
            id1: ID du premier contenu
            id2: ID du deuxième contenu
        
        Returns:
            float: score de similarité (0-1)
        """
        if content_type == 'film':
            if self._films_similarity is None:
                self.train()
            if self._films_ids is None:
                return 0.0
            if id1 not in self._films_ids or id2 not in self._films_ids:
                return 0.0
            idx1 = self._films_ids.index(id1)
            idx2 = self._films_ids.index(id2)
            return float(self._films_similarity[idx1][idx2])
        else:
            if self._musiques_similarity is None:
                self.train()
            if self._musiques_ids is None:
                return 0.0
            if id1 not in self._musiques_ids or id2 not in self._musiques_ids:
                return 0.0
            idx1 = self._musiques_ids.index(id1)
            idx2 = self._musiques_ids.index(id2)
            return float(self._musiques_similarity[idx1][idx2])
    
    def get_stats(self):
        """Obtenir les statistiques du moteur"""
        return {
            'nb_films': len(self._films_ids) if self._films_ids else 0,
            'nb_musiques': len(self._musiques_ids) if self._musiques_ids else 0,
            'features_films': self.features_films,
            'features_musiques': self.features_musiques,
            'trained': self._films_similarity is not None
        }

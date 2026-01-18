"""
Moteur de Règles d'Association (Apriori)
Basé sur le cours de Data Mining - M. Mohamed NEMICHE

Ce module implémente l'algorithme Apriori pour découvrir des patterns
de co-consommation : "Les utilisateurs qui ont regardé X ont aussi regardé Y"
"""
import pandas as pd
import numpy as np
from collections import defaultdict
from flask import current_app
from app import db
from app.models import Interaction, Film, Musique, User


class AprioriEngine:
    """
    Moteur de recommandation basé sur les règles d'association
    
    Métriques utilisées (selon le cours):
    - Support: P(A∩B) = fréquence de l'itemset
    - Confiance: P(B|A) = Support(A∩B) / Support(A)
    - Lift: Support(A∩B) / (Support(A) × Support(B))
    """
    
    def __init__(self):
        """Initialiser avec les paramètres de configuration"""
        config = current_app.config.get('RECOMMENDER_CONFIG', {})
        apriori_config = config.get('apriori', {})
        
        self.min_support = apriori_config.get('min_support', 0.05)
        self.min_confidence = apriori_config.get('min_confidence', 0.50)
        self.min_lift = apriori_config.get('min_lift', 1.5)
        
        self._rules = None
        self._last_update = None
    
    def _get_transactions(self):
        """
        Créer la matrice des transactions utilisateur-contenu
        Chaque transaction = ensemble des contenus consommés par un utilisateur
        
        Returns:
            dict: {user_id: set(content_ids)}
        """
        interactions = Interaction.query.filter(
            Interaction.action.in_(['achat', 'vue_complete', 'favori'])
        ).all()
        
        transactions = defaultdict(set)
        for inter in interactions:
            # Identifiant unique: type:id (ex: "film:1", "musique:5")
            content_key = f"{inter.content_type}:{inter.content_id}"
            transactions[inter.user_id].add(content_key)
        
        return dict(transactions)
    
    def _calculate_support(self, itemset, transactions):
        """
        Calculer le support d'un itemset
        Support = nombre de transactions contenant l'itemset / nombre total de transactions
        
        Args:
            itemset: set d'items
            transactions: dict des transactions
        
        Returns:
            float: support de l'itemset
        """
        if not transactions:
            return 0.0
        
        count = sum(1 for trans in transactions.values() if itemset.issubset(trans))
        return count / len(transactions)
    
    def _get_frequent_itemsets(self, transactions, min_support):
        """
        Trouver les itemsets fréquents avec l'algorithme Apriori
        
        Principe (selon le cours):
        1. Générer les candidats de taille k
        2. Élaguer ceux dont un sous-ensemble n'est pas fréquent
        3. Calculer le support
        4. Garder ceux au-dessus du seuil
        5. Répéter jusqu'à plus de candidats
        
        Args:
            transactions: dict des transactions
            min_support: support minimum
        
        Returns:
            dict: {frozenset: support}
        """
        # Étape 1: Items fréquents de taille 1
        all_items = set()
        for trans in transactions.values():
            all_items.update(trans)
        
        frequent_itemsets = {}
        
        # Itemsets de taille 1
        current_itemsets = []
        for item in all_items:
            itemset = frozenset([item])
            support = self._calculate_support(itemset, transactions)
            if support >= min_support:
                frequent_itemsets[itemset] = support
                current_itemsets.append(itemset)
        
        # Générer itemsets de taille k
        k = 2
        while current_itemsets:
            # Générer candidats de taille k
            candidates = self._generate_candidates(current_itemsets, k)
            
            # Calculer support et filtrer
            current_itemsets = []
            for candidate in candidates:
                support = self._calculate_support(candidate, transactions)
                if support >= min_support:
                    frequent_itemsets[candidate] = support
                    current_itemsets.append(candidate)
            
            k += 1
            
            # Limiter pour éviter explosion combinatoire
            if k > 4:
                break
        
        return frequent_itemsets
    
    def _generate_candidates(self, prev_itemsets, k):
        """
        Générer les candidats de taille k à partir des itemsets de taille k-1
        
        Args:
            prev_itemsets: liste des itemsets fréquents de taille k-1
            k: taille des candidats à générer
        
        Returns:
            list: candidats de taille k
        """
        candidates = []
        n = len(prev_itemsets)
        
        for i in range(n):
            for j in range(i + 1, n):
                # Union des deux itemsets
                union = prev_itemsets[i] | prev_itemsets[j]
                if len(union) == k and union not in candidates:
                    candidates.append(union)
        
        return candidates
    
    def _generate_rules(self, frequent_itemsets):
        """
        Générer les règles d'association à partir des itemsets fréquents
        
        Pour chaque itemset de taille >= 2:
        - Générer toutes les règles A -> B possibles
        - Calculer confiance et lift
        - Filtrer selon les seuils
        
        Args:
            frequent_itemsets: dict {frozenset: support}
        
        Returns:
            list: règles sous forme de dicts
        """
        rules = []
        
        for itemset, support in frequent_itemsets.items():
            if len(itemset) < 2:
                continue
            
            # Générer toutes les règles possibles
            for item in itemset:
                antecedent = frozenset([item])
                consequent = itemset - antecedent
                
                if not consequent:
                    continue
                
                # Calculer métriques
                ant_support = frequent_itemsets.get(antecedent, 0)
                cons_support = frequent_itemsets.get(consequent, 0)
                
                if ant_support == 0:
                    continue
                
                confidence = support / ant_support
                
                if cons_support > 0:
                    lift = support / (ant_support * cons_support)
                else:
                    lift = 0
                
                # Filtrer selon les seuils
                if confidence >= self.min_confidence and lift >= self.min_lift:
                    rules.append({
                        'antecedent': antecedent,
                        'consequent': consequent,
                        'support': support,
                        'confidence': confidence,
                        'lift': lift
                    })
        
        # Trier par lift décroissant
        rules.sort(key=lambda x: x['lift'], reverse=True)
        
        return rules
    
    def train(self):
        """
        Entraîner le moteur Apriori
        Découvre les règles d'association dans les données actuelles
        """
        transactions = self._get_transactions()
        
        if len(transactions) < 10:
            current_app.logger.warning("Pas assez de transactions pour Apriori")
            self._rules = []
            return
        
        frequent_itemsets = self._get_frequent_itemsets(transactions, self.min_support)
        self._rules = self._generate_rules(frequent_itemsets)
        
        current_app.logger.info(f"Apriori: {len(self._rules)} règles découvertes")
    
    def get_recommendations(self, user_id, n=10):
        """
        Obtenir des recommandations basées sur les règles d'association
        
        Principe:
        Pour chaque contenu consommé par l'utilisateur (antécédent),
        trouver les règles applicables et recommander les conséquents
        
        Args:
            user_id: ID de l'utilisateur
            n: nombre de recommandations
        
        Returns:
            dict: {'films': [...], 'musiques': [...]} avec scores
        """
        if self._rules is None:
            self.train()
        
        if not self._rules:
            return {'films': [], 'musiques': []}
        
        # Contenus de l'utilisateur
        user_interactions = Interaction.query.filter_by(user_id=user_id).filter(
            Interaction.action.in_(['achat', 'vue_complete', 'favori'])
        ).all()
        
        user_items = set()
        for inter in user_interactions:
            user_items.add(f"{inter.content_type}:{inter.content_id}")
        
        # Trouver les recommandations
        recommendations = defaultdict(float)
        
        for rule in self._rules:
            # Vérifier si l'antécédent est dans les contenus de l'utilisateur
            if rule['antecedent'].issubset(user_items):
                # Ajouter les conséquents comme recommandations
                for item in rule['consequent']:
                    if item not in user_items:  # Ne pas recommander ce qu'il a déjà
                        # Score = confiance × lift
                        score = rule['confidence'] * rule['lift']
                        recommendations[item] = max(recommendations[item], score)
        
        # Séparer films et musiques
        films_recs = []
        musiques_recs = []
        
        for item, score in sorted(recommendations.items(), key=lambda x: x[1], reverse=True):
            content_type, content_id = item.split(':')
            content_id = int(content_id)
            
            if content_type == 'film':
                film = Film.query.get(content_id)
                if film:
                    films_recs.append({
                        'content': film.to_dict(),
                        'score': min(score / 10, 1.0),  # Normaliser
                        'reason': f"Souvent regardé avec vos favoris (confiance: {score:.0%})"
                    })
            else:
                musique = Musique.query.get(content_id)
                if musique:
                    musiques_recs.append({
                        'content': musique.to_dict(),
                        'score': min(score / 10, 1.0),
                        'reason': f"Souvent écouté avec vos favoris (confiance: {score:.0%})"
                    })
        
        return {
            'films': films_recs[:n],
            'musiques': musiques_recs[:n]
        }
    
    def get_rules_for_content(self, content_type, content_id, n=5):
        """
        Obtenir les règles d'association pour un contenu spécifique
        
        Args:
            content_type: 'film' ou 'musique'
            content_id: ID du contenu
            n: nombre de règles
        
        Returns:
            list: règles applicables
        """
        if self._rules is None:
            self.train()
        
        content_key = f"{content_type}:{content_id}"
        applicable_rules = []
        
        for rule in self._rules:
            if frozenset([content_key]) == rule['antecedent']:
                applicable_rules.append(rule)
        
        return applicable_rules[:n]
    
    def get_stats(self):
        """Obtenir les statistiques du moteur"""
        if self._rules is None:
            self.train()
        
        return {
            'nb_rules': len(self._rules) if self._rules else 0,
            'min_support': self.min_support,
            'min_confidence': self.min_confidence,
            'min_lift': self.min_lift,
            'top_rules': self._rules[:5] if self._rules else []
        }

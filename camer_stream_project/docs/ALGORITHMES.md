# 🧠 Documentation des Algorithmes de Recommandation

## Vue d'Ensemble

CamerStream utilise un système de recommandation **hybride** qui combine trois approches complémentaires du Data Mining pour générer des recommandations personnalisées.

---

## 1. Règles d'Association (Apriori) - Poids: 40%

### Principe Théorique

L'algorithme Apriori, développé par Agrawal et Srikant en 1994, permet de découvrir des règles d'association dans de grandes bases de données transactionnelles.

**Concept clé**: Propriété anti-monotone
> Si un itemset est fréquent, tous ses sous-ensembles sont également fréquents.

### Métriques

#### Support
```
Support(A → B) = P(A ∩ B) = |transactions contenant A et B| / |total transactions|
```
- Mesure la fréquence d'apparition du pattern
- Seuil minimum: **5%**

#### Confiance
```
Confiance(A → B) = P(B|A) = Support(A ∩ B) / Support(A)
```
- Mesure la fiabilité de la règle
- Seuil minimum: **50%**

#### Lift
```
Lift(A → B) = Support(A ∩ B) / (Support(A) × Support(B))
```
- Mesure l'indépendance entre A et B
- Lift > 1: corrélation positive
- Lift = 1: indépendance
- Lift < 1: corrélation négative
- Seuil minimum: **1.5**

### Application dans CamerStream

```python
# Exemple de règle découverte
{Le Blanc d'Eyenga} → {Paris à tout prix}
- Support: 15%
- Confiance: 72%
- Lift: 2.3

# Interprétation: 72% des utilisateurs qui ont regardé 
# "Le Blanc d'Eyenga" ont aussi regardé "Paris à tout prix"
```

### Algorithme

```
1. Générer les itemsets candidats de taille k
2. Élaguer les candidats dont un sous-ensemble n'est pas fréquent
3. Scanner la base pour calculer le support
4. Conserver les itemsets avec support ≥ σ
5. Répéter jusqu'à convergence
```

---

## 2. Filtrage par Contenu (Content-Based) - Poids: 35%

### Principe Théorique

Le filtrage par contenu recommande des items similaires à ceux que l'utilisateur a appréciés, basé sur les caractéristiques intrinsèques des items.

### Vectorisation des Contenus

Chaque contenu est représenté par un vecteur de caractéristiques:

**Films:**
- Genre (one-hot): Comédie, Drame, Action, Romance, Thriller, Documentaire
- Origine (one-hot): Cameroun, France, USA, Nigeria, etc.
- Langue (one-hot): Français, Anglais, Pidgin, Ewondo, etc.
- Année (normalisée): Min-Max scaling
- Réalisateur (one-hot)

**Musiques:**
- Genre: Makossa, Bikutsi, Afrobeat, Hip-hop 237, etc.
- Langue
- Année
- Artiste

### Similarité Cosinus

```
cos(θ) = (A · B) / (||A|| × ||B||)
```

Où:
- A · B = produit scalaire des vecteurs
- ||A||, ||B|| = normes des vecteurs

**Interprétation:**
- cos(θ) = 1: items identiques
- cos(θ) = 0: items indépendants
- cos(θ) = -1: items opposés

### Exemple de Calcul

```python
Film A: [Comédie, Cameroun, Français, 2022]
Film B: [Comédie, Cameroun, Français/Pidgin, 2021]

Vecteur A: [1, 0, 0, ..., 1, 0, ..., 1, 0, ..., 0.95]
Vecteur B: [1, 0, 0, ..., 1, 0, ..., 1, 0.5, ..., 0.90]

Similarité = 0.87
```

---

## 3. Clustering Utilisateurs (K-Means) - Poids: 25%

### Principe Théorique

K-Means regroupe les utilisateurs en K clusters homogènes basés sur leurs comportements de consommation.

**Objectifs:**
- Maximiser la distance inter-cluster (séparation)
- Minimiser la distance intra-cluster (cohésion)

### Distance Euclidienne

```
d(Xi, Xj) = √Σ(Xik - Xjk)²
```

### Algorithme K-Means

```
1. Sélectionner K centroïdes initiaux aléatoirement
2. Affecter chaque observation au centroïde le plus proche
3. Recalculer les centroïdes (moyenne des observations)
4. Répéter 2-3 jusqu'à convergence
```

### Vecteur de Caractéristiques Utilisateur

```python
features = {
    # Distribution des genres (films)
    'film_comedie': 0.35,
    'film_drame': 0.25,
    'film_action': 0.15,
    
    # Distribution des genres (musiques)
    'musique_afrobeat': 0.40,
    'musique_makossa': 0.20,
    'musique_bikutsi': 0.15,
    
    # Ratio contenus camerounais
    'ratio_camerounais': 0.70,
    
    # Activité
    'nb_interactions': 45,
    
    # Note moyenne donnée
    'note_moyenne': 4.2
}
```

### Clusters Identifiés (K=5)

| Cluster | Nom | Description |
|---------|-----|-------------|
| 0 | Cinéphiles Camerounais | Fans de films locaux, comédies |
| 1 | Fans d'Afrobeat | Musique moderne, Hip-hop 237 |
| 2 | Mélomanes Makossa | Musique traditionnelle |
| 3 | Cinéphiles Internationaux | Goûts éclectiques |
| 4 | Découvreurs | Nouveaux utilisateurs |

---

## 4. Fusion Hybride

### Formule de Pondération

```
Score_Final = (Score_Apriori × 0.40) + (Score_ContentBased × 0.35) + (Score_Clustering × 0.25)
```

### Justification des Poids

| Algorithme | Poids | Justification |
|------------|-------|---------------|
| Apriori | 40% | Patterns de co-consommation très prédictifs |
| Content-Based | 35% | Cohérence thématique des recommandations |
| Clustering | 25% | Découverte de nouveaux contenus |

### Processus de Fusion

```python
def merge_recommendations(apriori_recs, content_recs, cluster_recs):
    merged = {}
    
    for rec in apriori_recs:
        merged[rec.id] = {
            'apriori_score': rec.score,
            'content_score': 0,
            'cluster_score': 0
        }
    
    for rec in content_recs:
        if rec.id in merged:
            merged[rec.id]['content_score'] = rec.score
        else:
            merged[rec.id] = {
                'apriori_score': 0,
                'content_score': rec.score,
                'cluster_score': 0
            }
    
    # ... même logique pour cluster_recs
    
    # Calculer score final
    for id, scores in merged.items():
        scores['final'] = (
            scores['apriori_score'] * 0.40 +
            scores['content_score'] * 0.35 +
            scores['cluster_score'] * 0.25
        )
    
    # Trier par score décroissant
    return sorted(merged.items(), key=lambda x: x[1]['final'], reverse=True)
```

---

## 5. Références Bibliographiques

1. **NEMICHE, M.** (2014-2015). *Cours de Data Mining*, Master MASI, Faculté des Sciences d'Agadir.

2. **AGRAWAL, R., & SRIKANT, R.** (1994). *Fast Algorithms for Mining Association Rules*. Proceedings of VLDB Conference.

3. **MacQUEEN, J.** (1967). *Some methods for classification and analysis of multivariate observations*. Proceedings of 5th Berkeley Symposium.

4. **RICCI, F., ROKACH, L., & SHAPIRA, B.** (2015). *Recommender Systems Handbook*. Springer.

5. **AGGARWAL, C.C.** (2016). *Recommender Systems: The Textbook*. Springer.

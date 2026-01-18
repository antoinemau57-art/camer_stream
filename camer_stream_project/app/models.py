"""
Modèles de données CamerStream
Définition des tables de la base de données
"""
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager


@login_manager.user_loader
def load_user(user_id):
    """Callback pour Flask-Login"""
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    """Modèle Utilisateur"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    age = db.Column(db.Integer)
    sexe = db.Column(db.String(10))
    ville = db.Column(db.String(50))
    solde = db.Column(db.Float, default=15000.0)  # Solde initial en FCFA
    cluster_id = db.Column(db.Integer, default=0)
    date_inscription = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relations
    interactions = db.relationship('Interaction', backref='user', lazy='dynamic')
    
    def set_password(self, password):
        """Hasher le mot de passe"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Vérifier le mot de passe"""
        return check_password_hash(self.password_hash, password)
    
    def can_afford(self, prix):
        """Vérifier si l'utilisateur peut acheter"""
        return self.solde >= prix
    
    def purchase(self, prix):
        """Effectuer un achat"""
        if self.can_afford(prix):
            self.solde -= prix
            return True
        return False
    
    def get_interactions_by_type(self, content_type):
        """Récupérer les interactions par type de contenu"""
        return self.interactions.filter_by(content_type=content_type).all()
    
    def get_purchased_films(self):
        """Récupérer les films achetés"""
        purchases = self.interactions.filter_by(
            content_type='film', 
            action='achat'
        ).all()
        return [Film.query.get(p.content_id) for p in purchases]
    
    def get_purchased_musiques(self):
        """Récupérer les musiques achetées"""
        purchases = self.interactions.filter_by(
            content_type='musique', 
            action='achat'
        ).all()
        return [Musique.query.get(p.content_id) for p in purchases]
    
    def get_favorites(self, content_type=None):
        """Récupérer les favoris"""
        query = self.interactions.filter_by(action='favori')
        if content_type:
            query = query.filter_by(content_type=content_type)
        return query.all()
    
    def has_purchased(self, content_type, content_id):
        """Vérifier si un contenu a été acheté"""
        return self.interactions.filter_by(
            content_type=content_type,
            content_id=content_id,
            action='achat'
        ).first() is not None
    
    def has_favorited(self, content_type, content_id):
        """Vérifier si un contenu est en favori"""
        return self.interactions.filter_by(
            content_type=content_type,
            content_id=content_id,
            action='favori'
        ).first() is not None
    
    def to_dict(self):
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'nom': self.nom,
            'email': self.email,
            'age': self.age,
            'ville': self.ville,
            'solde': self.solde,
            'cluster_id': self.cluster_id,
            'date_inscription': self.date_inscription.isoformat()
        }
    
    def __repr__(self):
        return f'<User {self.email}>'


class Film(db.Model):
    """Modèle Film"""
    __tablename__ = 'films'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    genre = db.Column(db.String(50), nullable=False, index=True)
    origine = db.Column(db.String(50), nullable=False)
    langue = db.Column(db.String(100))
    annee = db.Column(db.Integer)
    duree_min = db.Column(db.Integer)
    realisateur = db.Column(db.String(100))
    acteurs = db.Column(db.Text)
    description = db.Column(db.Text)
    prix = db.Column(db.Float, default=2000.0)
    note_moyenne = db.Column(db.Float, default=0.0)
    nb_notes = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(255))
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    
    def update_rating(self, new_rating):
        """Mettre à jour la note moyenne"""
        total = self.note_moyenne * self.nb_notes + new_rating
        self.nb_notes += 1
        self.note_moyenne = total / self.nb_notes
    
    def to_dict(self):
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'titre': self.titre,
            'genre': self.genre,
            'origine': self.origine,
            'langue': self.langue,
            'annee': self.annee,
            'duree_min': self.duree_min,
            'realisateur': self.realisateur,
            'acteurs': self.acteurs,
            'description': self.description,
            'prix': self.prix,
            'note_moyenne': round(self.note_moyenne, 1),
            'nb_notes': self.nb_notes,
            'image_url': self.image_url
        }
    
    def __repr__(self):
        return f'<Film {self.titre}>'


class Musique(db.Model):
    """Modèle Musique"""
    __tablename__ = 'musiques'
    
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(200), nullable=False)
    artiste = db.Column(db.String(100), nullable=False, index=True)
    genre = db.Column(db.String(50), nullable=False, index=True)
    langue = db.Column(db.String(100))
    annee = db.Column(db.Integer)
    duree_sec = db.Column(db.Integer)
    album = db.Column(db.String(100))
    description = db.Column(db.Text)
    prix = db.Column(db.Float, default=500.0)
    note_moyenne = db.Column(db.Float, default=0.0)
    nb_notes = db.Column(db.Integer, default=0)
    image_url = db.Column(db.String(255))
    date_ajout = db.Column(db.DateTime, default=datetime.utcnow)
    
    def get_duree_formatted(self):
        """Formater la durée en mm:ss"""
        if self.duree_sec:
            minutes = self.duree_sec // 60
            seconds = self.duree_sec % 60
            return f"{minutes}:{seconds:02d}"
        return "N/A"
    
    def update_rating(self, new_rating):
        """Mettre à jour la note moyenne"""
        total = self.note_moyenne * self.nb_notes + new_rating
        self.nb_notes += 1
        self.note_moyenne = total / self.nb_notes
    
    def to_dict(self):
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'titre': self.titre,
            'artiste': self.artiste,
            'genre': self.genre,
            'langue': self.langue,
            'annee': self.annee,
            'duree': self.get_duree_formatted(),
            'duree_sec': self.duree_sec,
            'album': self.album,
            'description': self.description,
            'prix': self.prix,
            'note_moyenne': round(self.note_moyenne, 1),
            'nb_notes': self.nb_notes,
            'image_url': self.image_url
        }
    
    def __repr__(self):
        return f'<Musique {self.titre} - {self.artiste}>'


class Interaction(db.Model):
    """Modèle Interaction (cœur du système de recommandation)"""
    __tablename__ = 'interactions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    content_type = db.Column(db.String(20), nullable=False)  # 'film' ou 'musique'
    content_id = db.Column(db.Integer, nullable=False, index=True)
    action = db.Column(db.String(20), nullable=False)  # achat, vue, favori, partage, clic
    rating = db.Column(db.Integer)  # Note 1-5 (nullable)
    pourcentage_vu = db.Column(db.Integer, default=0)  # 0-100
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    # Index composite pour les requêtes fréquentes
    __table_args__ = (
        db.Index('idx_user_content', 'user_id', 'content_type', 'content_id'),
    )
    
    def get_weight(self):
        """Obtenir le poids de l'interaction pour les recommandations"""
        from flask import current_app
        weights = current_app.config.get('ACTION_WEIGHTS', {})
        return weights.get(self.action, 1)
    
    def get_content(self):
        """Récupérer le contenu associé"""
        if self.content_type == 'film':
            return Film.query.get(self.content_id)
        elif self.content_type == 'musique':
            return Musique.query.get(self.content_id)
        return None
    
    def to_dict(self):
        """Convertir en dictionnaire"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'content_type': self.content_type,
            'content_id': self.content_id,
            'action': self.action,
            'rating': self.rating,
            'pourcentage_vu': self.pourcentage_vu,
            'timestamp': self.timestamp.isoformat()
        }
    
    def __repr__(self):
        return f'<Interaction {self.user_id} -> {self.content_type}:{self.content_id} ({self.action})>'


class AssociationRule(db.Model):
    """Modèle pour stocker les règles d'association pré-calculées"""
    __tablename__ = 'association_rules'
    
    id = db.Column(db.Integer, primary_key=True)
    antecedent_type = db.Column(db.String(20), nullable=False)
    antecedent_id = db.Column(db.Integer, nullable=False)
    consequent_type = db.Column(db.String(20), nullable=False)
    consequent_id = db.Column(db.Integer, nullable=False)
    support = db.Column(db.Float, nullable=False)
    confidence = db.Column(db.Float, nullable=False)
    lift = db.Column(db.Float, nullable=False)
    date_calculated = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'antecedent': f"{self.antecedent_type}:{self.antecedent_id}",
            'consequent': f"{self.consequent_type}:{self.consequent_id}",
            'support': round(self.support, 4),
            'confidence': round(self.confidence, 4),
            'lift': round(self.lift, 4)
        }


class UserCluster(db.Model):
    """Modèle pour stocker les informations des clusters"""
    __tablename__ = 'user_clusters'
    
    id = db.Column(db.Integer, primary_key=True)
    cluster_id = db.Column(db.Integer, unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    centroid = db.Column(db.Text)  # JSON du centroïde
    nb_users = db.Column(db.Integer, default=0)
    date_updated = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        return {
            'cluster_id': self.cluster_id,
            'name': self.name,
            'description': self.description,
            'nb_users': self.nb_users
        }

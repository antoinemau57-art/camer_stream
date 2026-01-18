"""
Formulaires WTForms pour CamerStream
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, IntegerField, SelectField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo, ValidationError, Optional, NumberRange
from app.models import User


class LoginForm(FlaskForm):
    """Formulaire de connexion"""
    email = StringField('Email', validators=[
        DataRequired(message='L\'email est requis'),
        Email(message='Email invalide')
    ])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(message='Le mot de passe est requis')
    ])
    remember_me = BooleanField('Se souvenir de moi')
    submit = SubmitField('Se connecter')


class RegisterForm(FlaskForm):
    """Formulaire d'inscription"""
    nom = StringField('Nom complet', validators=[
        DataRequired(message='Le nom est requis'),
        Length(min=2, max=100, message='Le nom doit faire entre 2 et 100 caractères')
    ])
    email = StringField('Email', validators=[
        DataRequired(message='L\'email est requis'),
        Email(message='Email invalide')
    ])
    password = PasswordField('Mot de passe', validators=[
        DataRequired(message='Le mot de passe est requis'),
        Length(min=6, message='Le mot de passe doit faire au moins 6 caractères')
    ])
    password2 = PasswordField('Confirmer le mot de passe', validators=[
        DataRequired(message='Veuillez confirmer le mot de passe'),
        EqualTo('password', message='Les mots de passe ne correspondent pas')
    ])
    age = IntegerField('Âge', validators=[
        Optional(),
        NumberRange(min=13, max=120, message='L\'âge doit être entre 13 et 120 ans')
    ])
    sexe = SelectField('Sexe', choices=[
        ('', 'Sélectionner...'),
        ('M', 'Masculin'),
        ('F', 'Féminin'),
        ('Autre', 'Autre')
    ], validators=[Optional()])
    ville = SelectField('Ville', choices=[
        ('', 'Sélectionner...'),
        ('Douala', 'Douala'),
        ('Yaoundé', 'Yaoundé'),
        ('Bafoussam', 'Bafoussam'),
        ('Bamenda', 'Bamenda'),
        ('Garoua', 'Garoua'),
        ('Maroua', 'Maroua'),
        ('Buea', 'Buea'),
        ('Limbé', 'Limbé'),
        ('Kribi', 'Kribi'),
        ('Ebolowa', 'Ebolowa'),
        ('Autre', 'Autre')
    ], validators=[Optional()])
    submit = SubmitField('Créer mon compte')
    
    def validate_email(self, email):
        """Vérifier que l'email n'est pas déjà utilisé"""
        user = User.query.filter_by(email=email.data.lower()).first()
        if user:
            raise ValidationError('Cet email est déjà utilisé. Veuillez en choisir un autre.')


class ProfileForm(FlaskForm):
    """Formulaire de modification du profil"""
    nom = StringField('Nom complet', validators=[
        DataRequired(message='Le nom est requis'),
        Length(min=2, max=100)
    ])
    age = IntegerField('Âge', validators=[
        Optional(),
        NumberRange(min=13, max=120)
    ])
    sexe = SelectField('Sexe', choices=[
        ('', 'Sélectionner...'),
        ('M', 'Masculin'),
        ('F', 'Féminin'),
        ('Autre', 'Autre')
    ])
    ville = SelectField('Ville', choices=[
        ('', 'Sélectionner...'),
        ('Douala', 'Douala'),
        ('Yaoundé', 'Yaoundé'),
        ('Bafoussam', 'Bafoussam'),
        ('Bamenda', 'Bamenda'),
        ('Garoua', 'Garoua'),
        ('Maroua', 'Maroua'),
        ('Buea', 'Buea'),
        ('Limbé', 'Limbé'),
        ('Kribi', 'Kribi'),
        ('Ebolowa', 'Ebolowa'),
        ('Autre', 'Autre')
    ])
    submit = SubmitField('Mettre à jour')


class ChangePasswordForm(FlaskForm):
    """Formulaire de changement de mot de passe"""
    old_password = PasswordField('Mot de passe actuel', validators=[
        DataRequired(message='Le mot de passe actuel est requis')
    ])
    new_password = PasswordField('Nouveau mot de passe', validators=[
        DataRequired(message='Le nouveau mot de passe est requis'),
        Length(min=6, message='Le mot de passe doit faire au moins 6 caractères')
    ])
    new_password2 = PasswordField('Confirmer le nouveau mot de passe', validators=[
        DataRequired(),
        EqualTo('new_password', message='Les mots de passe ne correspondent pas')
    ])
    submit = SubmitField('Changer le mot de passe')


class RatingForm(FlaskForm):
    """Formulaire de notation"""
    rating = SelectField('Note', choices=[
        ('5', '⭐⭐⭐⭐⭐ Excellent'),
        ('4', '⭐⭐⭐⭐ Très bien'),
        ('3', '⭐⭐⭐ Bien'),
        ('2', '⭐⭐ Moyen'),
        ('1', '⭐ Décevant')
    ], validators=[DataRequired()])
    submit = SubmitField('Noter')


class SearchForm(FlaskForm):
    """Formulaire de recherche"""
    query = StringField('Rechercher', validators=[
        DataRequired(message='Entrez un terme de recherche'),
        Length(min=2, max=100)
    ])
    content_type = SelectField('Type', choices=[
        ('all', 'Tout'),
        ('films', 'Films'),
        ('musiques', 'Musiques')
    ])
    submit = SubmitField('Rechercher')


# ==================== FORMULAIRES D'AJOUT DE CONTENU ====================

class FilmForm(FlaskForm):
    """Formulaire d'ajout/modification de film"""
    titre = StringField('Titre du film', validators=[
        DataRequired(message='Le titre est requis'),
        Length(min=2, max=200)
    ])
    genre = SelectField('Genre', choices=[
        ('Comédie', 'Comédie'), ('Drame', 'Drame'), ('Action', 'Action'),
        ('Romance', 'Romance'), ('Thriller', 'Thriller'), ('Documentaire', 'Documentaire'),
        ('Historique', 'Historique'), ('Horreur', 'Horreur'), ('Animation', 'Animation'),
        ('Autre', 'Autre')
    ], validators=[DataRequired()])
    origine = SelectField('Origine', choices=[
        ('Cameroun', 'Cameroun'), ('Nigeria', 'Nigeria'), ('France', 'France'),
        ('USA', 'USA'), ('Sénégal', 'Sénégal'), ('Côte d\'Ivoire', 'Côte d\'Ivoire'),
        ('RDC', 'RDC'), ('Ghana', 'Ghana'), ('Autre', 'Autre')
    ], validators=[DataRequired()])
    langue = StringField('Langue(s)', validators=[
        DataRequired(message='La langue est requise'), Length(max=100)
    ])
    annee = IntegerField('Année de sortie', validators=[
        DataRequired(message='L\'année est requise'),
        NumberRange(min=1900, max=2030, message='Année invalide')
    ])
    duree_min = IntegerField('Durée (minutes)', validators=[
        Optional(), NumberRange(min=1, max=500)
    ])
    realisateur = StringField('Réalisateur', validators=[Optional(), Length(max=100)])
    acteurs = StringField('Acteurs principaux', validators=[Optional(), Length(max=300)])
    description = StringField('Description', validators=[Optional(), Length(max=1000)])
    prix = IntegerField('Prix (FCFA)', validators=[
        DataRequired(), NumberRange(min=0, max=50000)
    ], default=2000)
    image_url = StringField('URL de l\'affiche', validators=[Optional(), Length(max=255)])
    submit = SubmitField('Ajouter le film')


class MusiqueForm(FlaskForm):
    """Formulaire d'ajout/modification de musique"""
    titre = StringField('Titre', validators=[
        DataRequired(message='Le titre est requis'), Length(min=2, max=200)
    ])
    artiste = StringField('Artiste', validators=[
        DataRequired(message='L\'artiste est requis'), Length(min=2, max=100)
    ])
    genre = SelectField('Genre', choices=[
        ('Afrobeat', 'Afrobeat'), ('Makossa', 'Makossa'), ('Bikutsi', 'Bikutsi'),
        ('Hip-hop 237', 'Hip-hop 237'), ('Variété', 'Variété'), ('Gospel', 'Gospel'),
        ('RnB', 'RnB'), ('Bend-skin', 'Bend-skin'), ('Assiko', 'Assiko'),
        ('Reggae', 'Reggae'), ('Autre', 'Autre')
    ], validators=[DataRequired()])
    langue = StringField('Langue(s)', validators=[DataRequired(), Length(max=100)])
    annee = IntegerField('Année', validators=[
        DataRequired(), NumberRange(min=1900, max=2030)
    ])
    duree_min = IntegerField('Minutes', validators=[Optional(), NumberRange(min=0, max=60)], default=3)
    duree_sec = IntegerField('Secondes', validators=[Optional(), NumberRange(min=0, max=59)], default=30)
    album = StringField('Album', validators=[Optional(), Length(max=100)])
    description = StringField('Description', validators=[Optional(), Length(max=500)])
    prix = IntegerField('Prix (FCFA)', validators=[DataRequired(), NumberRange(min=0, max=10000)], default=500)
    image_url = StringField('URL de la pochette', validators=[Optional(), Length(max=255)])
    submit = SubmitField('Ajouter la musique')

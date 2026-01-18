"""
Routes de l'application CamerStream
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify, current_app
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models import User, Film, Musique, Interaction
from app.forms import LoginForm, RegisterForm, ProfileForm, RatingForm, FilmForm, MusiqueForm
from app.recommender import HybridRecommender

# Blueprints
main_bp = Blueprint('main', __name__)
auth_bp = Blueprint('auth', __name__)
api_bp = Blueprint('api', __name__)
admin_bp = Blueprint('admin', __name__)


# ==================== ROUTES PRINCIPALES ====================

@main_bp.route('/')
def index():
    """Page d'accueil"""
    films_populaires = Film.query.order_by(Film.note_moyenne.desc()).limit(6).all()
    musiques_populaires = Musique.query.order_by(Musique.note_moyenne.desc()).limit(6).all()
    
    recommendations = None
    if current_user.is_authenticated:
        try:
            recommender = HybridRecommender()
            recommendations = recommender.get_recommendations(current_user.id, n=6)
        except Exception as e:
            current_app.logger.error(f"Erreur recommandations: {e}")
    
    return render_template('index.html',
                         films_populaires=films_populaires,
                         musiques_populaires=musiques_populaires,
                         recommendations=recommendations)


@main_bp.route('/films')
def films():
    """Catalogue des films"""
    page = request.args.get('page', 1, type=int)
    genre = request.args.get('genre', '')
    origine = request.args.get('origine', '')
    
    query = Film.query
    
    if genre:
        query = query.filter_by(genre=genre)
    if origine:
        query = query.filter_by(origine=origine)
    
    films = query.order_by(Film.date_ajout.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    
    genres = db.session.query(Film.genre).distinct().all()
    origines = db.session.query(Film.origine).distinct().all()
    
    return render_template('catalogue/films.html',
                         films=films,
                         genres=[g[0] for g in genres],
                         origines=[o[0] for o in origines],
                         current_genre=genre,
                         current_origine=origine)


@main_bp.route('/films/<int:id>')
def film_detail(id):
    """Détail d'un film"""
    film = Film.query.get_or_404(id)
    
    is_purchased = False
    is_favorite = False
    user_rating = None
    
    if current_user.is_authenticated:
        is_purchased = current_user.has_purchased('film', id)
        is_favorite = current_user.has_favorited('film', id)
        rating_interaction = Interaction.query.filter_by(
            user_id=current_user.id,
            content_type='film',
            content_id=id
        ).filter(Interaction.rating.isnot(None)).first()
        if rating_interaction:
            user_rating = rating_interaction.rating
    
    # Films similaires
    similar_films = Film.query.filter(
        Film.id != id,
        Film.genre == film.genre
    ).limit(4).all()
    
    return render_template('catalogue/film_detail.html',
                         film=film,
                         is_purchased=is_purchased,
                         is_favorite=is_favorite,
                         user_rating=user_rating,
                         similar_films=similar_films)


@main_bp.route('/musiques')
def musiques():
    """Catalogue des musiques"""
    page = request.args.get('page', 1, type=int)
    genre = request.args.get('genre', '')
    artiste = request.args.get('artiste', '')
    
    query = Musique.query
    
    if genre:
        query = query.filter_by(genre=genre)
    if artiste:
        query = query.filter_by(artiste=artiste)
    
    musiques = query.order_by(Musique.date_ajout.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    
    genres = db.session.query(Musique.genre).distinct().all()
    artistes = db.session.query(Musique.artiste).distinct().all()
    
    return render_template('catalogue/musiques.html',
                         musiques=musiques,
                         genres=[g[0] for g in genres],
                         artistes=[a[0] for a in artistes],
                         current_genre=genre,
                         current_artiste=artiste)


@main_bp.route('/musiques/<int:id>')
def musique_detail(id):
    """Détail d'une musique"""
    musique = Musique.query.get_or_404(id)
    
    is_purchased = False
    is_favorite = False
    user_rating = None
    
    if current_user.is_authenticated:
        is_purchased = current_user.has_purchased('musique', id)
        is_favorite = current_user.has_favorited('musique', id)
        rating_interaction = Interaction.query.filter_by(
            user_id=current_user.id,
            content_type='musique',
            content_id=id
        ).filter(Interaction.rating.isnot(None)).first()
        if rating_interaction:
            user_rating = rating_interaction.rating
    
    # Musiques du même artiste
    same_artist = Musique.query.filter(
        Musique.id != id,
        Musique.artiste == musique.artiste
    ).limit(4).all()
    
    return render_template('catalogue/musique_detail.html',
                         musique=musique,
                         is_purchased=is_purchased,
                         is_favorite=is_favorite,
                         user_rating=user_rating,
                         same_artist=same_artist)


@main_bp.route('/recommendations')
@login_required
def recommendations():
    """Page des recommandations personnalisées"""
    try:
        recommender = HybridRecommender()
        
        # Recommandations globales
        all_recommendations = recommender.get_recommendations(current_user.id, n=12)
        
        # Recommandations par algorithme (pour visualisation)
        apriori_recs = recommender.get_apriori_recommendations(current_user.id, n=4)
        clustering_recs = recommender.get_clustering_recommendations(current_user.id, n=4)
        content_recs = recommender.get_content_based_recommendations(current_user.id, n=4)
        
    except Exception as e:
        current_app.logger.error(f"Erreur recommandations: {e}")
        all_recommendations = {'films': [], 'musiques': []}
        apriori_recs = {'films': [], 'musiques': []}
        clustering_recs = {'films': [], 'musiques': []}
        content_recs = {'films': [], 'musiques': []}
    
    return render_template('user/recommendations.html',
                         recommendations=all_recommendations,
                         apriori_recs=apriori_recs,
                         clustering_recs=clustering_recs,
                         content_recs=content_recs)


@main_bp.route('/algorithms')
def algorithms():
    """Page d'explication des algorithmes"""
    return render_template('algorithms.html')


@main_bp.route('/profile')
@login_required
def profile():
    """Profil utilisateur"""
    purchased_films = current_user.get_purchased_films()
    purchased_musiques = current_user.get_purchased_musiques()
    favorites = current_user.get_favorites()
    
    # Statistiques
    stats = {
        'total_films': len(purchased_films),
        'total_musiques': len(purchased_musiques),
        'total_favorites': len(favorites),
        'total_spent': sum(f.prix for f in purchased_films if f) + sum(m.prix for m in purchased_musiques if m)
    }
    
    return render_template('user/profile.html',
                         purchased_films=purchased_films,
                         purchased_musiques=purchased_musiques,
                         favorites=favorites,
                         stats=stats)


# ==================== ROUTES D'AUTHENTIFICATION ====================

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Connexion"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower()).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember_me.data)
            flash('Connexion réussie ! Bienvenue sur CamerStream.', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('main.index'))
        flash('Email ou mot de passe incorrect.', 'danger')
    
    return render_template('auth/login.html', form=form)


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    """Inscription"""
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        user = User(
            nom=form.nom.data,
            email=form.email.data.lower(),
            age=form.age.data,
            sexe=form.sexe.data if form.sexe.data else None,
            ville=form.ville.data if form.ville.data else None
        )
        user.set_password(form.password.data)
        
        db.session.add(user)
        db.session.commit()
        
        flash('Compte créé avec succès ! Vous pouvez maintenant vous connecter.', 'success')
        return redirect(url_for('auth.login'))
    
    return render_template('auth/register.html', form=form)


@auth_bp.route('/logout')
@login_required
def logout():
    """Déconnexion"""
    logout_user()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('main.index'))


# ==================== ROUTES API ====================

@api_bp.route('/films')
def api_films():
    """API - Liste des films"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    films = Film.query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'films': [f.to_dict() for f in films.items],
        'total': films.total,
        'pages': films.pages,
        'current_page': films.page
    })


@api_bp.route('/films/<int:id>')
def api_film(id):
    """API - Détail d'un film"""
    film = Film.query.get_or_404(id)
    return jsonify(film.to_dict())


@api_bp.route('/musiques')
def api_musiques():
    """API - Liste des musiques"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    
    musiques = Musique.query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'musiques': [m.to_dict() for m in musiques.items],
        'total': musiques.total,
        'pages': musiques.pages,
        'current_page': musiques.page
    })


@api_bp.route('/musiques/<int:id>')
def api_musique(id):
    """API - Détail d'une musique"""
    musique = Musique.query.get_or_404(id)
    return jsonify(musique.to_dict())


@api_bp.route('/recommendations')
@login_required
def api_recommendations():
    """API - Recommandations personnalisées"""
    n = request.args.get('n', 10, type=int)
    
    try:
        recommender = HybridRecommender()
        recommendations = recommender.get_recommendations(current_user.id, n=n)
        return jsonify(recommendations)
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@api_bp.route('/purchase', methods=['POST'])
@login_required
def api_purchase():
    """API - Achat de contenu"""
    data = request.get_json()
    content_type = data.get('content_type')
    content_id = data.get('content_id')
    
    if content_type not in ['film', 'musique']:
        return jsonify({'error': 'Type de contenu invalide'}), 400
    
    # Vérifier si déjà acheté
    if current_user.has_purchased(content_type, content_id):
        return jsonify({'error': 'Contenu déjà acheté'}), 400
    
    # Récupérer le contenu
    if content_type == 'film':
        content = Film.query.get(content_id)
    else:
        content = Musique.query.get(content_id)
    
    if not content:
        return jsonify({'error': 'Contenu non trouvé'}), 404
    
    # Vérifier le solde
    if not current_user.can_afford(content.prix):
        return jsonify({'error': 'Solde insuffisant'}), 400
    
    # Effectuer l'achat
    current_user.purchase(content.prix)
    
    # Enregistrer l'interaction
    interaction = Interaction(
        user_id=current_user.id,
        content_type=content_type,
        content_id=content_id,
        action='achat'
    )
    db.session.add(interaction)
    db.session.commit()
    
    return jsonify({
        'success': True,
        'new_balance': current_user.solde,
        'message': f'{content.titre} acheté avec succès !'
    })


@api_bp.route('/favorite', methods=['POST'])
@login_required
def api_favorite():
    """API - Ajouter/Retirer des favoris"""
    data = request.get_json()
    content_type = data.get('content_type')
    content_id = data.get('content_id')
    
    if content_type not in ['film', 'musique']:
        return jsonify({'error': 'Type de contenu invalide'}), 400
    
    # Vérifier si déjà en favori
    existing = Interaction.query.filter_by(
        user_id=current_user.id,
        content_type=content_type,
        content_id=content_id,
        action='favori'
    ).first()
    
    if existing:
        # Retirer des favoris
        db.session.delete(existing)
        db.session.commit()
        return jsonify({'success': True, 'action': 'removed'})
    else:
        # Ajouter aux favoris
        interaction = Interaction(
            user_id=current_user.id,
            content_type=content_type,
            content_id=content_id,
            action='favori'
        )
        db.session.add(interaction)
        db.session.commit()
        return jsonify({'success': True, 'action': 'added'})


@api_bp.route('/rate', methods=['POST'])
@login_required
def api_rate():
    """API - Noter un contenu"""
    data = request.get_json()
    content_type = data.get('content_type')
    content_id = data.get('content_id')
    rating = data.get('rating')
    
    if content_type not in ['film', 'musique']:
        return jsonify({'error': 'Type de contenu invalide'}), 400
    
    if not rating or rating < 1 or rating > 5:
        return jsonify({'error': 'Note invalide (1-5)'}), 400
    
    # Récupérer ou créer l'interaction de notation
    interaction = Interaction.query.filter_by(
        user_id=current_user.id,
        content_type=content_type,
        content_id=content_id,
        action='note'
    ).first()
    
    if interaction:
        interaction.rating = rating
    else:
        interaction = Interaction(
            user_id=current_user.id,
            content_type=content_type,
            content_id=content_id,
            action='note',
            rating=rating
        )
        db.session.add(interaction)
    
    # Mettre à jour la note moyenne du contenu
    if content_type == 'film':
        content = Film.query.get(content_id)
    else:
        content = Musique.query.get(content_id)
    
    if content:
        content.update_rating(rating)
    
    db.session.commit()
    
    return jsonify({
        'success': True,
        'rating': rating,
        'new_average': round(content.note_moyenne, 1) if content else None
    })


@api_bp.route('/user/profile')
@login_required
def api_user_profile():
    """API - Profil utilisateur"""
    return jsonify(current_user.to_dict())


# ==================== ROUTES D'ADMINISTRATION ====================

@admin_bp.route('/add')
@login_required
def admin_index():
    """Page d'administration - Ajouter du contenu"""
    return render_template('admin/index.html')


@admin_bp.route('/add/film', methods=['GET', 'POST'])
@login_required
def add_film():
    """Ajouter un nouveau film"""
    form = FilmForm()
    
    if form.validate_on_submit():
        film = Film(
            titre=form.titre.data,
            genre=form.genre.data,
            origine=form.origine.data,
            langue=form.langue.data,
            annee=form.annee.data,
            duree_min=form.duree_min.data,
            realisateur=form.realisateur.data,
            acteurs=form.acteurs.data,
            description=form.description.data,
            prix=form.prix.data,
            image_url=form.image_url.data if form.image_url.data else None
        )
        db.session.add(film)
        db.session.commit()
        flash(f'Le film "{film.titre}" a été ajouté avec succès !', 'success')
        return redirect(url_for('main.film_detail', id=film.id))
    
    return render_template('admin/add_film.html', form=form)


@admin_bp.route('/add/musique', methods=['GET', 'POST'])
@login_required
def add_musique():
    """Ajouter une nouvelle musique"""
    form = MusiqueForm()
    
    if form.validate_on_submit():
        duree_totale = (form.duree_min.data or 0) * 60 + (form.duree_sec.data or 0)
        musique = Musique(
            titre=form.titre.data,
            artiste=form.artiste.data,
            genre=form.genre.data,
            langue=form.langue.data,
            annee=form.annee.data,
            duree_sec=duree_totale if duree_totale > 0 else None,
            album=form.album.data if form.album.data else None,
            description=form.description.data,
            prix=form.prix.data,
            image_url=form.image_url.data if form.image_url.data else None
        )
        db.session.add(musique)
        db.session.commit()
        flash(f'La musique "{musique.titre}" a été ajoutée avec succès !', 'success')
        return redirect(url_for('main.musique_detail', id=musique.id))
    
    return render_template('admin/add_musique.html', form=form)


@admin_bp.route('/edit/film/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_film(id):
    """Modifier un film"""
    film = Film.query.get_or_404(id)
    form = FilmForm(obj=film)
    
    if form.validate_on_submit():
        film.titre = form.titre.data
        film.genre = form.genre.data
        film.origine = form.origine.data
        film.langue = form.langue.data
        film.annee = form.annee.data
        film.duree_min = form.duree_min.data
        film.realisateur = form.realisateur.data
        film.acteurs = form.acteurs.data
        film.description = form.description.data
        film.prix = form.prix.data
        film.image_url = form.image_url.data
        db.session.commit()
        flash(f'Le film "{film.titre}" a été modifié !', 'success')
        return redirect(url_for('main.film_detail', id=film.id))
    
    form.submit.label.text = 'Modifier le film'
    return render_template('admin/add_film.html', form=form, film=film, edit_mode=True)


@admin_bp.route('/edit/musique/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_musique(id):
    """Modifier une musique"""
    musique = Musique.query.get_or_404(id)
    form = MusiqueForm(obj=musique)
    
    if request.method == 'GET' and musique.duree_sec:
        form.duree_min.data = musique.duree_sec // 60
        form.duree_sec.data = musique.duree_sec % 60
    
    if form.validate_on_submit():
        duree_totale = (form.duree_min.data or 0) * 60 + (form.duree_sec.data or 0)
        musique.titre = form.titre.data
        musique.artiste = form.artiste.data
        musique.genre = form.genre.data
        musique.langue = form.langue.data
        musique.annee = form.annee.data
        musique.duree_sec = duree_totale if duree_totale > 0 else None
        musique.album = form.album.data
        musique.description = form.description.data
        musique.prix = form.prix.data
        musique.image_url = form.image_url.data
        db.session.commit()
        flash(f'La musique "{musique.titre}" a été modifiée !', 'success')
        return redirect(url_for('main.musique_detail', id=musique.id))
    
    form.submit.label.text = 'Modifier la musique'
    return render_template('admin/add_musique.html', form=form, musique=musique, edit_mode=True)


@admin_bp.route('/delete/film/<int:id>', methods=['POST'])
@login_required
def delete_film(id):
    """Supprimer un film"""
    film = Film.query.get_or_404(id)
    titre = film.titre
    Interaction.query.filter_by(content_type='film', content_id=id).delete()
    db.session.delete(film)
    db.session.commit()
    flash(f'Le film "{titre}" a été supprimé.', 'info')
    return redirect(url_for('main.films'))


@admin_bp.route('/delete/musique/<int:id>', methods=['POST'])
@login_required
def delete_musique(id):
    """Supprimer une musique"""
    musique = Musique.query.get_or_404(id)
    titre = musique.titre
    Interaction.query.filter_by(content_type='musique', content_id=id).delete()
    db.session.delete(musique)
    db.session.commit()
    flash(f'La musique "{titre}" a été supprimée.', 'info')
    return redirect(url_for('main.musiques'))

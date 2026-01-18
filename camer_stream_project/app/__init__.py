"""
CamerStream - Application Factory
Plateforme de streaming de films et musiques camerounais
"""
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from config import config

# Extensions
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Veuillez vous connecter pour accéder à cette page.'
login_manager.login_message_category = 'info'


def create_app(config_name='default'):
    """
    Factory function pour créer l'application Flask
    
    Args:
        config_name: Nom de la configuration ('development', 'testing', 'production')
    
    Returns:
        Application Flask configurée
    """
    app = Flask(__name__)
    app.config.from_object(config[config_name])
    
    # Initialiser les extensions
    db.init_app(app)
    login_manager.init_app(app)
    
    # Enregistrer les blueprints
    from app.routes import main_bp, auth_bp, api_bp, admin_bp
    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(api_bp, url_prefix='/api')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    
    # Créer les tables si elles n'existent pas
    with app.app_context():
        db.create_all()
    
    # Context processor pour les templates
    @app.context_processor
    def inject_config():
        from app.models import Film, Musique
        return {
            'app_name': app.config['APP_NAME'],
            'app_version': app.config['APP_VERSION'],
            'genres_films': app.config['GENRES_FILMS'],
            'genres_musiques': app.config['GENRES_MUSIQUES'],
            'Film': Film,
            'Musique': Musique
        }
    
    return app

"""
Point d'entrée de l'application CamerStream
"""
import os
from app import create_app

# Déterminer la configuration
config_name = os.environ.get('FLASK_ENV', 'development')
app = create_app(config_name)

if __name__ == '__main__':
    # Configuration du serveur de développement
    debug = config_name == 'development'
    port = int(os.environ.get('PORT', 5000))
    
    print(f"""
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║   🎬 CamerStream - Plateforme de Streaming Camerounais      ║
    ║                                                              ║
    ║   Serveur démarré sur: http://localhost:{port}                ║
    ║   Mode: {config_name.upper():12}                                    ║
    ║                                                              ║
    ║   Compte démo: demo@camerstream.cm / demo123                ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """)
    
    app.run(host='0.0.0.0', port=port, debug=debug)

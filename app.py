# app.py
# Point d'entrée principal de l'application Flask

from flask import Flask, g

from config import SECRET_KEY, MAIL_CONFIG, MAIL_ENABLED
from database import Session
from extensions import mail

from routes.auth import auth_bp
from routes.main import main_bp
from routes.profil import profil_bp
from routes.reservations import reservations_bp

# CREATION DE L'APPLICATION
app = Flask(__name__)
app.secret_key = SECRET_KEY['SECRET_KEY']

# CONFIGURATION EMAIL
if MAIL_ENABLED:
    app.config.update(MAIL_CONFIG)
    mail.init_app(app)
else:
    print("Service d'envoi d'e-mails désactivé.")


# SESSION BASE DE DONNEES
@app.before_request
def before_request():
    g.db_session = Session()


@app.teardown_request
def teardown_request(exception):

    db_session = getattr(
        g,
        'db_session',
        None
    )

    if db_session is not None:
        if exception:
            db_session.rollback()
        db_session.close()


# BLUEPRINTS
app.register_blueprint(auth_bp)
app.register_blueprint(main_bp)
app.register_blueprint(profil_bp)
app.register_blueprint(reservations_bp)


# LANCEMENT
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)


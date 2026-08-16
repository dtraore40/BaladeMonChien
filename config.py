# config.py : fichier de configuration pour la connexion à la base de données et les paramètres de l'application

import os
from dotenv import load_dotenv

# Charger les variables depuis le fichier .env
load_dotenv()

# Lire les variables d’environnement
SECRET_KEY = {'SECRET_KEY':os.getenv('SECRET_KEY')}

# Dictionnaire de configuration de la connexion à la base de données
DB_CONFIG = {
    'host': os.getenv('MYSQL_HOST'),
    'port': int(os.getenv('MYSQL_PORT', 3306)),
    'user': os.getenv('MYSQL_USER'),
    'password': os.getenv('MYSQL_PASSWORD'),
    'db': os.getenv('MYSQL_DB')
}

print("Configuration de la base de données: OK!", DB_CONFIG['host'])


# Dictionnaire de configuration mail
MAIL_CONFIG = {
    'MAIL_SERVER': os.getenv('MAIL_SERVER'),
    'MAIL_PORT': int(os.getenv('MAIL_PORT', 587)),
    'MAIL_USE_TLS': os.getenv('MAIL_USE_TLS', 'True').lower() in ['true', '1', 'yes'], # Sécuriser la connexion au serveur SMTP
    'MAIL_USERNAME': os.getenv('MAIL_USERNAME'),
    'MAIL_PASSWORD': os.getenv('MAIL_PASSWORD'),
    'MAIL_DEFAULT_SENDER': os.getenv('MAIL_DEFAULT_SENDER')
}

MAIL_ENABLED = bool(
    MAIL_CONFIG['MAIL_USERNAME'] and
    MAIL_CONFIG['MAIL_PASSWORD']
)

if MAIL_CONFIG['MAIL_USERNAME']:
    print("Configuration des emails : OK !", MAIL_CONFIG['MAIL_USERNAME'])
else:
    print("Configuration des emails : désactivée")

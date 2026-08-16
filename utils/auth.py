# utils/auth.py
# Fonctions liées à l'authentification

from functools import wraps
from flask import session, flash, redirect, url_for


def login_required(f):
    """
    Vérifie que l'utilisateur est connecté
    avant d'autoriser l'accès à une route.
    """
    
    @wraps(f)
    def decorated_function(*args, **kwargs):

        if 'user_id' not in session:
            flash(
                'Veuillez vous connecter pour accéder à cette page.',
                'danger'
            )
            return redirect(url_for('auth.connexion'))

        return f(*args, **kwargs)

    return decorated_function

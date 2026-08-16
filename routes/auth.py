# routes/auth.py
# Routes liées à l'authentification

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, g
from models import Utilisateur, Proprietaire, Baladeur, TypeUtilisateur
from werkzeug.security import generate_password_hash
from config import MAIL_ENABLED
from extensions import mail
from flask_mail import Message
import random
from datetime import datetime, timedelta

auth_bp = Blueprint('auth', __name__)

# ============================================================
# CONNEXION
# ============================================================

@auth_bp.route('/connexion', methods=['GET', 'POST'])
def connexion():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        db_session = g.db_session
        
        user = db_session.query(Utilisateur).filter(
            ((Utilisateur.email == email) | (Utilisateur.id_utilisateur == email))
        ).first()

        if user and user.check_password(password):
            session['user_id'] = user.id_utilisateur
            session['user_status'] = user.type_utilisateur.value

            if user.type_utilisateur == TypeUtilisateur.proprietaire:
                linked_profile = db_session.query(Proprietaire).filter_by(id_utilisateur_fk=user.id_utilisateur).first()
                session['profile_id'] = linked_profile.id_proprio if linked_profile else None
                session['user_name'] = linked_profile.prenom_proprio if linked_profile else "Propriétaire"
            elif user.type_utilisateur == TypeUtilisateur.baladeur:
                linked_profile = db_session.query(Baladeur).filter_by(id_utilisateur_fk=user.id_utilisateur).first()
                session['profile_id'] = linked_profile.id_baladeur if linked_profile else None
                session['user_name'] = linked_profile.prenom_baladeur if linked_profile else "Baladeur"

            flash('Connexion réussie !', 'success')
            return redirect(url_for('main.tableau_de_bord'))
        else:
            flash('Email ou mot de passe incorrect.', 'danger')

    return render_template('connexion.html')

# ============================================================
# INSCRIPTION
# ============================================================

@auth_bp.route('/inscription', methods=['GET', 'POST'])
def inscription():
    if request.method == 'POST':
        id_utilisateur = request.form['id_utilisateur']
        nom = request.form['nom']
        prenom = request.form['prenom']
        localisation = request.form['localisation']
        email = request.form['email']
        statut_compte = request.form['statut_compte']
        mot_de_passe = request.form['mot_de_passe']
        confirm_mot_de_passe = request.form['confirm_mot_de_passe']

        if mot_de_passe != confirm_mot_de_passe:
            flash('Les mots de passe ne correspondent pas.', 'danger')
            return render_template('inscription.html', form_data=request.form)

        db_session = g.db_session
        try:
            if db_session.query(Utilisateur).filter_by(email=email).first():
                flash('Cet email est déjà utilisé.', 'danger')
                return render_template('inscription.html', form_data=request.form)

            if db_session.query(Utilisateur).filter_by(id_utilisateur=id_utilisateur).first():
                flash('Cet identifiant utilisateur est déjà pris. Veuillez en choisir un autre.', 'danger')
                return render_template('inscription.html', form_data=request.form)

            hashed_password = generate_password_hash(mot_de_passe)
            new_user_common = Utilisateur(
                id_utilisateur=id_utilisateur,
                email=email,
                mot_de_passe_hash=hashed_password,
                type_utilisateur=TypeUtilisateur[statut_compte]
            )
            db_session.add(new_user_common)

            if statut_compte == TypeUtilisateur.proprietaire.value:
                new_profile = Proprietaire(nom_proprio=nom, prenom_proprio=prenom, localisation_proprio=localisation, id_utilisateur_fk=id_utilisateur)
            elif statut_compte == TypeUtilisateur.baladeur.value:
                new_profile = Baladeur(nom_baladeur=nom, prenom_baladeur=prenom, localisation_baladeur=localisation, id_utilisateur_fk=id_utilisateur)
            else:
                flash('Statut de compte invalide.', 'danger')
                db_session.rollback()
                return render_template('inscription.html', form_data=request.form)

            db_session.add(new_profile)
            db_session.commit()
            flash('Inscription réussie ! Vous pouvez maintenant vous connecter.', 'success')
            return redirect(url_for('auth.connexion'))

        except Exception as e:
            db_session.rollback()
            flash(f"Une erreur est survenue lors de l'inscription : {e}", 'danger')

    return render_template('inscription.html')

# ============================================================
# MOT DE PASSE OUBLIE
# ============================================================

@auth_bp.route('/mot_de_passe_oublie', methods=['GET', 'POST'])
def mot_de_passe_oublie():
    if request.method == 'POST':
        email = request.form['email']
        db_session = g.db_session
        user = db_session.query(Utilisateur).filter_by(email=email).first()

        if user:
            code = str(random.randint(100000, 999999))
            session['reset_code'] = code
            session['reset_email'] = email
            session['user_id_to_reset'] = user.id_utilisateur
            session['reset_code_expire'] = (datetime.utcnow() + timedelta(minutes=10)).isoformat()

            msg = Message('Code de réinitialisation', recipients=[email])
            msg.body = f'BALADETOUTOU!\n\nBonjour,\n\nVotre code de réinitialisation est : {code}\n\nMerci.'

            if MAIL_ENABLED:
                mail.send(msg)
                flash('Un code de réinitialisation a été envoyé à votre adresse e-mail. Il expire dans 10 minutes', 'info')
                return redirect(url_for('auth.verifier_code'))
            else:
                flash("La réinitialisation par e-mail n'est pas disponible sur cette installation.", "warning")
                return redirect(url_for('auth.mot_de_passe_oublie'))
        else:
            flash('Aucun compte trouvé avec cet email.', 'danger')

    return render_template('mot_de_passe_oublie.html')

# ============================================================
# NETTOYAGE SESSION RESET
# ============================================================

def _reset_session():
    session.pop('reset_email', None)
    session.pop('user_id_to_reset', None)
    session.pop('reset_code', None)
    session.pop('reset_code_expire', None)
    session.pop('reset_attempts', None)

# ============================================================
# VERIFICATION CODE
# ============================================================

@auth_bp.route('/verifier_code', methods=['GET', 'POST'])
def verifier_code():
    if 'reset_email' not in session or 'reset_code_expire' not in session:
        flash("Veuillez d'abord entrer votre email pour réinitialiser le mot de passe.", 'warning')
        return redirect(url_for('auth.mot_de_passe_oublie'))

    expiration = datetime.fromisoformat(session['reset_code_expire'])
    if datetime.utcnow() > expiration:
        flash('Le code de réinitialisation a expiré. Veuillez recommencer.', 'danger')
        _reset_session()
        return redirect(url_for('auth.mot_de_passe_oublie'))

    if 'reset_attempts' not in session:
        session['reset_attempts'] = 0

    if request.method == 'POST':
        code_saisi = request.form['code']
        code_correct = session.get('reset_code')

        if code_saisi == code_correct:
            session['reset_attempts'] = 0
            flash('Code vérifié. Vous pouvez maintenant définir un nouveau mot de passe.', 'success')
            return redirect(url_for('auth.nouveau_mot_de_passe'))
        else:
            session['reset_attempts'] += 1
            if session['reset_attempts'] >= 3:
                flash('Trop de tentatives. Le code a été invalidé. Veuillez recommencer.', 'danger')
                _reset_session()
                return redirect(url_for('auth.mot_de_passe_oublie'))
            else:
                remaining = 3 - session['reset_attempts']
                flash(f'Code incorrect. Il vous reste {remaining} tentative(s).', 'danger')

    return render_template('verifier_code.html')

# ============================================================
# NOUVEAU MOT DE PASSE
# ============================================================

@auth_bp.route('/nouveau_mot_de_passe', methods=['GET', 'POST'])
def nouveau_mot_de_passe():
    if 'reset_email' not in session or 'user_id_to_reset' not in session:
        flash('Processus de réinitialisation non initié ou expiré.', 'danger')
        return redirect(url_for('auth.mot_de_passe_oublie'))

    if 'reset_code_expire' not in session or datetime.utcnow() > datetime.fromisoformat(session['reset_code_expire']):
        flash('Le code de réinitialisation a expiré. Veuillez recommencer.', 'danger')
        _reset_session()
        return redirect(url_for('auth.mot_de_passe_oublie'))

    if request.method == 'POST':
        new_password = request.form['new_password']
        confirm_password = request.form['confirm_password']

        if new_password != confirm_password:
            flash('Les mots de passe ne correspondent pas.', 'danger')
            return render_template('nouveau_mot_de_passe.html')

        db_session = g.db_session
        try:
            user = db_session.query(Utilisateur).filter_by(id_utilisateur=session['user_id_to_reset']).first()
            if user:
                user.set_password(new_password)
                db_session.commit()
                _reset_session()
                flash('Votre mot de passe a été réinitialisé avec succès. Connectez-vous.', 'success')
                return redirect(url_for('auth.connexion'))
            else:
                flash('Utilisateur non trouvé pour la réinitialisation.', 'danger')
        except Exception as e:
            db_session.rollback()
            flash(f'Erreur lors de la mise à jour du mot de passe : {e}', 'danger')

    return render_template('nouveau_mot_de_passe.html')

# ============================================================
# DECONNEXION
# ============================================================

@auth_bp.route('/deconnexion')
def deconnexion():
    session.clear()
    flash('Vous avez été déconnecté.', 'info')
    return redirect(url_for('main.index'))

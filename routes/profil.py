# routes/profil.py
# Routes relatives aux profils, animaux et activités

from flask import Blueprint, render_template, request, redirect, url_for, session, flash, g
from models import Utilisateur, Proprietaire, Baladeur, Animal, Activite, Reservation, TypeUtilisateur
from sqlalchemy.exc import IntegrityError
from utils.auth import login_required

profil_bp = Blueprint('profil', __name__)

# PROFIL
@profil_bp.route('/profil')
@login_required
def profil():
    db_session = g.db_session
    user_id = session['user_id']
    user_status = session['user_status']
    
    profile_info = None
    items = []

    try:
        user = db_session.query(Utilisateur).filter_by(id_utilisateur=user_id).first()

        if user_status == TypeUtilisateur.proprietaire.value:
            profile_info = db_session.query(Proprietaire).filter_by(id_utilisateur_fk=user_id).first()
            if profile_info:
                items = db_session.query(Animal).filter_by(id_proprio=profile_info.id_proprio).all()

        elif user_status == TypeUtilisateur.baladeur.value:
            profile_info = db_session.query(Baladeur).filter_by(id_utilisateur_fk=user_id).first()
            if profile_info:
                items = db_session.query(Activite).filter_by(id_baladeur=profile_info.id_baladeur).all()

    except Exception as e:
        flash(f"Erreur lors du chargement du profil : {e}", "danger")

    return render_template(
        'profil.html',
        user=user,
        profile_info=profile_info,
        items=items,
        user_status=user_status
    )

# ============================================================
# AJOUTER ANIMAL
# ============================================================

@profil_bp.route('/profil/ajouter_animal', methods=['GET', 'POST'])
@login_required
def ajouter_animal():
    if session.get('user_status') != TypeUtilisateur.proprietaire.value:
        flash("Vous n'avez pas la permission d'ajouter un animal.", "danger")
        return redirect(url_for('profil.profil'))

    db_session = g.db_session

    if request.method == 'POST':
        nom_animal = request.form['nom_animal'].strip()
        type_animal = request.form['type_animal'].strip()
        id_proprio = session.get('profile_id')

        if not id_proprio:
            flash("Impossible d'ajouter l'animal. Informations de propriétaire manquantes.", "danger")
            return redirect(url_for('profil.profil'))

        try:
            existing_animal = db_session.query(Animal).filter(
                Animal.nom_animal == nom_animal,
                Animal.type_animal == type_animal,
                Animal.id_proprio == id_proprio
            ).first()

            if existing_animal:
                flash(f"Vous avez déjà un animal nommé '{nom_animal}' de type '{type_animal}'.", "danger")
                return render_template('ajouter_animal.html')

            new_animal = Animal(
                nom_animal=nom_animal,
                type_animal=type_animal,
                id_proprio=id_proprio
            )

            db_session.add(new_animal)
            db_session.commit()
            flash('Animal ajouté avec succès !', 'success')
            return redirect(url_for('profil.profil'))

        except IntegrityError:
            db_session.rollback()
            flash(f"Un animal avec le nom '{nom_animal}' et le type '{type_animal}' existe déjà pour ce propriétaire.", "danger")
            return render_template('ajouter_animal.html')

        except Exception as e:
            db_session.rollback()
            flash(f"Erreur lors de l'ajout de l'animal : {e}", "danger")

    return render_template('ajouter_animal.html')

# ============================================================
# RETIRER ANIMAL
# ============================================================

@profil_bp.route('/profil/retirer_animal/<int:animal_id>', methods=['POST'])
@login_required
def retirer_animal(animal_id):
    if session.get('user_status') != TypeUtilisateur.proprietaire.value:
        flash("Vous n'avez pas la permission de retirer cet animal.", "danger")
        return redirect(url_for('profil.profil'))

    db_session = g.db_session
    id_proprio = session.get('profile_id')

    if not id_proprio:
        flash("Impossible de retirer l'animal. Informations de propriétaire manquantes.", "danger")
        return redirect(url_for('profil.profil'))

    try:
        animal = db_session.query(Animal).filter_by(id_animal=animal_id, id_proprio=id_proprio).first()

        if animal:
            active_reservations = db_session.query(Reservation).filter_by(id_animal=animal.id_animal).count()

            if active_reservations > 0:
                flash(f"Impossible de retirer l'animal '{animal.nom_animal}'. Il a {active_reservations} réservation(s) en cours.", "warning")
                return redirect(url_for('profil.profil'))

            db_session.delete(animal)
            db_session.commit()
            flash('Animal retiré avec succès.', 'success')
        else:
            flash("Animal non trouvé ou vous n'avez pas la permission de le retirer.", "danger")

    except Exception as e:
        db_session.rollback()
        flash(f"Erreur lors du retrait de l'animal : {e}", "danger")

    return redirect(url_for('profil.profil'))

# ============================================================
# AJOUTER ACTIVITE
# ============================================================

@profil_bp.route('/profil/ajouter_activite', methods=['GET', 'POST'])
@login_required
def ajouter_activite():
    if session.get('user_status') != TypeUtilisateur.baladeur.value:
        flash("Vous n'avez pas la permission d'ajouter une activité.", "danger")
        return redirect(url_for('profil.profil'))

    db_session = g.db_session

    if request.method == 'POST':
        activite_name = request.form['activite_name'].strip()
        creneau = request.form['creneau'].strip()
        nombre_animaux = request.form['nombre_animaux']
        type_animal = request.form['type_animal'].strip()
        tarif = request.form['tarif']
        id_baladeur = session.get('profile_id')

        if not id_baladeur:
            flash("Impossible d'ajouter l'activité. Informations de baladeur manquantes.", "danger")
            return redirect(url_for('profil.profil'))

        try:
            existing_activite = db_session.query(Activite).filter(
                Activite.activite == activite_name,
                Activite.creneau == creneau,
                Activite.id_baladeur == id_baladeur
            ).first()

            if existing_activite:
                flash(f"Vous avez déjà une activité de type '{activite_name}' au créneau '{creneau}'.", "danger")
                return render_template('ajouter_activite.html')

            new_activite = Activite(
                activite=activite_name,
                creneau=creneau,
                nombre_animaux=int(nombre_animaux),
                type_animal=type_animal,
                tarif=float(tarif),
                id_baladeur=id_baladeur
            )

            db_session.add(new_activite)
            db_session.commit()
            flash('Activité ajoutée avec succès !', 'success')
            return redirect(url_for('profil.profil'))

        except ValueError:
            flash("Veuillez entrer des nombres valides pour 'Nombre d'animaux' et 'Tarif'.", "danger")
            db_session.rollback()
            return render_template('ajouter_activite.html')

        except IntegrityError:
            db_session.rollback()
            flash(f"Une activité de type '{activite_name}' au créneau '{creneau}' existe déjà pour ce baladeur.", "danger")
            return render_template('ajouter_activite.html')

        except Exception as e:
            db_session.rollback()
            flash(f"Erreur lors de l'ajout de l'activité : {e}", "danger")

    return render_template('ajouter_activite.html')

# ============================================================
# RETIRER ACTIVITE
# ============================================================

@profil_bp.route('/profil/retirer_activite/<int:activite_id>', methods=['POST'])
@login_required
def retirer_activite(activite_id):
    if session.get('user_status') != TypeUtilisateur.baladeur.value:
        flash("Vous n'avez pas la permission de retirer cette activité.", "danger")
        return redirect(url_for('profil.profil'))

    db_session = g.db_session
    id_baladeur = session.get('profile_id')

    if not id_baladeur:
        flash("Impossible de retirer l'activité. Informations de baladeur manquantes.", "danger")
        return redirect(url_for('profil.profil'))

    try:
        activite = db_session.query(Activite).filter_by(id_activite=activite_id, id_baladeur=id_baladeur).first()

        if activite:
            active_reservations = db_session.query(Reservation).filter_by(id_activite=activite.id_activite).count()

            if active_reservations > 0:
                flash(f"Impossible de retirer l'activité '{activite.activite}'. Il y a {active_reservations} réservation(s) en cours.", "warning")
                return redirect(url_for('profil.profil'))

            db_session.delete(activite)
            db_session.commit()
            flash('Activité retirée avec succès.', 'success')
        else:
            flash("Activité non trouvée ou vous n'avez pas la permission de la retirer.", "danger")

    except Exception as e:
        db_session.rollback()
        flash(f"Erreur lors du retrait de l'activité : {e}", "danger")

    return redirect(url_for('profil.profil'))

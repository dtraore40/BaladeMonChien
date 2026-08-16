# routes/main.py
# Routes principales de l'application

from flask import Blueprint, render_template, request, session, g, flash
from sqlalchemy import func
from models import Activite, Baladeur, Animal, Reservation, TypeUtilisateur
from utils.auth import login_required

main_bp = Blueprint('main', __name__)

# ============================================================
# PAGE D'ACCUEIL
# ============================================================

@main_bp.route('/')
def index():
    return render_template('index.html')


# ============================================================
# TABLEAU DE BORD
# ============================================================

@main_bp.route('/tableau_de_bord', methods=['GET', 'POST'])
@login_required
def tableau_de_bord():
    db_session = g.db_session
    query = db_session.query(Activite).join(Baladeur)

    selected_activite_type = request.form.get('filter_activite_type')
    selected_animal_type = request.form.get('filter_animal_type')
    selected_creneau = request.form.get('filter_creneau')
    search_nombre_animaux = request.form.get('search_nombre_animaux')
    search_localisation = request.form.get('search_localisation')
    search_tarif_min = request.form.get('search_tarif_min')
    search_tarif_max = request.form.get('search_tarif_max')

    if selected_activite_type:
        query = query.filter(Activite.activite == selected_activite_type)
    if selected_animal_type:
        query = query.filter(Activite.type_animal == selected_animal_type)
    if selected_creneau:
        query = query.filter(Activite.creneau == selected_creneau)

    if search_nombre_animaux:
        try:
            query = query.filter(Activite.nombre_animaux == int(search_nombre_animaux))
        except ValueError:
            flash("Le nombre d'animaux doit être un nombre entier.", "warning")

    if search_localisation:
        query = query.filter(Baladeur.localisation_baladeur.ilike(f'%{search_localisation}%'))

    if search_tarif_min:
        try:
            query = query.filter(Activite.tarif >= float(search_tarif_min))
        except ValueError:
            flash("Le tarif minimum doit être un nombre.", "warning")

    if search_tarif_max:
        try:
            query = query.filter(Activite.tarif <= float(search_tarif_max))
        except ValueError:
            flash("Le tarif maximum doit être un nombre.", "warning")

    filters_active = any([
        selected_activite_type, selected_animal_type, selected_creneau,
        search_nombre_animaux, search_localisation, search_tarif_min, search_tarif_max
    ])

    if request.method == 'GET' or not filters_active:
        total_activites = db_session.query(Activite).count()
        if total_activites > 0:
            random_ids = [id_ for (id_,) in db_session.query(Activite.id_activite).order_by(func.random()).limit(10).all()]
            if random_ids:
                query = db_session.query(Activite).join(Baladeur).filter(Activite.id_activite.in_(random_ids))
            else:
                query = db_session.query(Activite).join(Baladeur).limit(0)
        else:
            query = db_session.query(Activite).join(Baladeur).limit(0)
    
    activites = query.all()
    # Calcul du nombre de places disponibles pour chaque activité
    for activite in activites:

        reservations_actives = (
            db_session
            .query(Reservation)
            .filter(Reservation.id_activite == activite.id_activite, 
                    Reservation.statut_reservation != 'réalisée').count()
        )
        activite.places_disponibles = max(0, activite.nombre_animaux - reservations_actives)

    owner_animals = []

    if session.get('user_status') == TypeUtilisateur.proprietaire.value:
        profile_id = session.get('profile_id')
        if profile_id:
            owner_animals = db_session.query(Animal).filter_by(id_proprio=profile_id).all()

    return render_template(
        'tableau_de_bord.html',
        activites=activites,
        owner_animals=owner_animals,
        selected_activite_type=selected_activite_type,
        selected_animal_type=selected_animal_type,
        selected_creneau=selected_creneau,
        search_nombre_animaux=search_nombre_animaux,
        search_localisation=search_localisation,
        search_tarif_min=search_tarif_min,
        search_tarif_max=search_tarif_max
    )

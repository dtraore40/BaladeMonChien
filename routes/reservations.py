# routes/reservations.py
# Routes relatives aux réservations et aux activités réalisées

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash,
    g
)

from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from models import (
    Reservation,
    Animal,
    Activite,
    ActiviteRealisee,
    TypeUtilisateur
)

from utils.auth import login_required

from datetime import datetime


reservations_bp = Blueprint(
    'reservations',
    __name__
)


# ============================================================
# RESERVER UNE ACTIVITE
# ============================================================

@reservations_bp.route(
    '/reserver_activite/<int:activite_id>',
    methods=['POST']
)
@login_required
def reserver_activite(activite_id):

    if (
        session.get('user_status')
        != TypeUtilisateur.proprietaire.value
    ):

        flash(
            "Seuls les propriétaires peuvent "
            "réserver des activités.",
            "danger"
        )

        return redirect(
            url_for('main.tableau_de_bord')
        )

    selected_animal_id = request.form.get(
        'selected_animal_id'
    )

    if not selected_animal_id:

        flash(
            "Veuillez sélectionner un animal "
            "pour la réservation.",
            "danger"
        )

        return redirect(
            url_for('main.tableau_de_bord')
        )

    db_session = g.db_session

    id_proprio = session.get('profile_id')

    try:

        animal = (
            db_session
            .query(Animal)
            .filter_by(
                id_animal=selected_animal_id,
                id_proprio=id_proprio
            )
            .first()
        )

        if not animal:

            flash(
                "Cet animal n'appartient pas à votre "
                "compte ou n'existe pas.",
                "danger"
            )

            return redirect(
                url_for('main.tableau_de_bord')
            )

        activite = (
            db_session
            .query(Activite)
            .filter_by(
                id_activite=activite_id
            )
            .first()
        )

        if not activite:

            flash(
                "L'activité que vous essayez "
                "de réserver n'existe pas.",
                "danger"
            )

            return redirect(
                url_for('main.tableau_de_bord')
            )

        # Vérification 1 : type d'animal
        if animal.type_animal != activite.type_animal:

            flash(
                f"L'animal sélectionné n'est pas "
                f"du type requis pour cette activité "
                f"({activite.type_animal}).",
                "warning"
            )

            return redirect(
                url_for('main.tableau_de_bord')
            )

        # Vérification 2 : conflit de créneau
        conflicting_reservation = (
            db_session
            .query(Reservation)
            .join(
                Activite,
                Reservation.id_activite ==
                Activite.id_activite
            )
            .filter(
                Reservation.id_animal ==
                animal.id_animal,

                Activite.creneau ==
                activite.creneau,

                Reservation.statut_reservation
                != 'réalisée'
            )
            .first()
        )

        if conflicting_reservation:

            flash(
                "Cet animal a déjà une réservation "
                "pour un autre service sur le "
                "même créneau.",
                "warning"
            )

            return redirect(
                url_for('main.tableau_de_bord')
            )

        # Vérification 3 : activité pleine
        current_reservations_count = (
            db_session
            .query(Reservation)
            .filter(
                Reservation.id_activite ==
                activite_id,

                Reservation.statut_reservation
                != 'réalisée'
            )
            .count()
        )

        if (
            current_reservations_count
            >= activite.nombre_animaux
        ):

            flash(
                "Le nombre maximal d'animaux "
                "pour cette activité est déjà atteint.",
                "warning"
            )

            return redirect(
                url_for('main.tableau_de_bord')
            )

        new_reservation = Reservation(
            id_activite=activite_id,
            id_animal=int(selected_animal_id),
            statut_reservation='en attente'
        )

        db_session.add(new_reservation)

        db_session.commit()

        flash(
            "Réservation effectuée avec succès ! "
            "En attente de confirmation.",
            "success"
        )

    except IntegrityError:

        db_session.rollback()

        flash(
            "Une erreur d'intégrité s'est produite "
            "(réservation peut-être en doublon).",
            "danger"
        )

    except Exception as e:

        db_session.rollback()

        flash(
            f"Erreur lors de la réservation : {e}",
            "danger"
        )

    return redirect(
        url_for('main.tableau_de_bord')
    )


# ============================================================
# MES RESERVATIONS
# ============================================================

@reservations_bp.route('/mes_reservations')
@login_required
def mes_reservations():

    db_session = g.db_session

    user_status = session.get(
        'user_status'
    )

    user_id = session.get(
        'profile_id'
    )

    # --------------------------------------------------------
    # PROPRIETAIRE
    # --------------------------------------------------------

    if (
        user_status
        == TypeUtilisateur.proprietaire.value
    ):

        reservations = (
            db_session
            .query(Reservation)
            .join(
                Animal,
                Reservation.id_animal ==
                Animal.id_animal
            )
            .join(
                Activite,
                Reservation.id_activite ==
                Activite.id_activite
            )
            .filter(
                Animal.id_proprio == user_id
            )
            .all()
        )

        return render_template(
            'mes_reservations_proprio.html',
            reservations=reservations
        )

    # --------------------------------------------------------
    # BALADEUR
    # --------------------------------------------------------

    elif (
        user_status
        == TypeUtilisateur.baladeur.value
    ):

        reservations = (
            db_session
            .query(Reservation)
            .join(
                Activite,
                Reservation.id_activite ==
                Activite.id_activite
            )
            .filter(
                Activite.id_baladeur == user_id
            )
            .all()
        )

        revenus_total = (
            db_session
            .query(
                func.sum(Activite.tarif)
            )
            .join(
                Reservation,
                Reservation.id_activite ==
                Activite.id_activite
            )
            .join(
                ActiviteRealisee,
                ActiviteRealisee.id_reservation ==
                Reservation.id_reservation
            )
            .filter(
                Activite.id_baladeur == user_id
            )
            .scalar()
        ) or 0.0

        return render_template(
            'mes_reservations_baladeur.html',
            reservations=reservations,
            revenus_total=revenus_total
        )


# ============================================================
# CONFIRMER UNE RESERVATION
# ============================================================

@reservations_bp.route(
    '/confirmer_reservation/<int:reservation_id>',
    methods=['POST']
)
@login_required
def confirmer_reservation(reservation_id):

    if (
        session.get('user_status')
        != TypeUtilisateur.baladeur.value
    ):

        flash(
            "Accès non autorisé.",
            "danger"
        )

        return redirect(
            url_for('reservations.mes_reservations')
        )

    db_session = g.db_session

    # IMPORTANT :
    # Vérifie que la réservation appartient bien
    # à une activité du baladeur connecté.
    reservation = (
        db_session
        .query(Reservation)
        .join(Activite)
        .filter(
            Reservation.id_reservation ==
            reservation_id,

            Activite.id_baladeur ==
            session.get('profile_id')
        )
        .first()
    )

    if reservation:

        reservation.statut_reservation = 'confirmée'

        db_session.commit()

        flash(
            "Réservation confirmée.",
            "success"
        )

    else:

        flash(
            "Réservation introuvable ou "
            "vous n'avez pas l'autorisation "
            "de la modifier.",
            "danger"
        )

    return redirect(
        url_for('reservations.mes_reservations')
    )


# ============================================================
# VALIDER UNE ACTIVITE REALISEE
# ============================================================

@reservations_bp.route(
    '/valider_reservation/<int:reservation_id>',
    methods=['POST']
)
@login_required
def valider_reservation(reservation_id):

    if (
        session.get('user_status')
        != TypeUtilisateur.baladeur.value
    ):

        flash(
            "Accès non autorisé.",
            "danger"
        )

        return redirect(
            url_for('reservations.mes_reservations')
        )

    db_session = g.db_session

    # IMPORTANT :
    # Vérifie également que la réservation
    # appartient au baladeur connecté.
    reservation = (
        db_session
        .query(Reservation)
        .join(Activite)
        .filter(
            Reservation.id_reservation ==
            reservation_id,

            Activite.id_baladeur ==
            session.get('profile_id')
        )
        .first()
    )

    if (
        reservation
        and reservation.statut_reservation
        == 'confirmée'
    ):

        reservation.statut_reservation = 'réalisée'

        activite = (
            db_session
            .query(Activite)
            .get(
                reservation.id_activite
            )
        )

        activite_realisee = ActiviteRealisee(
            id_reservation=reservation_id,
            date_realisation=datetime.now().date(),
            montant=activite.tarif
        )

        db_session.add(
            activite_realisee
        )

        db_session.commit()

        flash(
            "Activité marquée comme réalisée.",
            "success"
        )

    else:

        flash(
            "Réservation non confirmée, "
            "introuvable ou vous n'avez pas "
            "l'autorisation de la modifier.",
            "danger"
        )

    return redirect(
        url_for('reservations.mes_reservations')
    )

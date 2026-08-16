# models.py : définition des modèles SQLAlchemy pour les tables de la base de données

from sqlalchemy import (
    Column, Integer, String, Float, ForeignKey, Enum, UniqueConstraint, CheckConstraint
)
from sqlalchemy.orm import relationship, declarative_base
import enum
from werkzeug.security import generate_password_hash, check_password_hash

Base = declarative_base()

class TypeUtilisateur(enum.Enum):
    proprietaire = "proprietaire"
    baladeur = "baladeur"

class Utilisateur(Base):
    __tablename__ = 'utilisateurs'

    id_utilisateur = Column(String(20), primary_key=True)
    email = Column(String(100), unique=True, nullable=False)
    mot_de_passe_hash = Column(String(200), nullable=False) 
    type_utilisateur = Column(Enum(TypeUtilisateur), nullable=False)

    proprietaires = relationship("Proprietaire", back_populates="utilisateur", uselist=False)
    baladeurs = relationship("Baladeur", back_populates="utilisateur", uselist=False)

    def set_password(self, password):
        self.mot_de_passe_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.mot_de_passe_hash, password)


class Proprietaire(Base):
    __tablename__ = 'proprietaires'

    id_proprio = Column(Integer, primary_key=True, autoincrement=True)
    nom_proprio = Column(String(50))
    prenom_proprio = Column(String(50))
    localisation_proprio = Column(String(100))
    id_utilisateur_fk = Column(String(20), ForeignKey('utilisateurs.id_utilisateur'), unique=True, nullable=False) 

    utilisateur = relationship("Utilisateur", back_populates="proprietaires")
    animaux = relationship("Animal", back_populates="proprietaire")


class Baladeur(Base):
    __tablename__ = 'baladeurs'

    id_baladeur = Column(Integer, primary_key=True, autoincrement=True)
    nom_baladeur = Column(String(50))
    prenom_baladeur = Column(String(50))
    localisation_baladeur = Column(String(100))
    id_utilisateur_fk = Column(String(20), ForeignKey('utilisateurs.id_utilisateur'), unique=True, nullable=False) 
    utilisateur = relationship("Utilisateur", back_populates="baladeurs")
    activites = relationship("Activite", back_populates="baladeur")


class Animal(Base):
    __tablename__ = 'animaux'

    id_animal = Column(Integer, primary_key=True, autoincrement=True)
    nom_animal = Column(String(100), nullable=False)
    type_animal = Column(String(50), nullable=False)
    id_proprio = Column(Integer, ForeignKey('proprietaires.id_proprio'), nullable=False)

    __table_args__ = (
        UniqueConstraint('nom_animal', 'type_animal', 'id_proprio', name='_nom_type_proprio_uc'),
    )

    proprietaire = relationship("Proprietaire", back_populates="animaux")
    reservations = relationship("Reservation", back_populates="animal")


class Activite(Base):
    __tablename__ = 'activites'

    id_activite = Column(Integer, primary_key=True, autoincrement=True)
    activite = Column(String(100), nullable=False) # Type d'activité (Balade, Garde, etc.)
    creneau = Column(String(50), nullable=False)
    nombre_animaux = Column(Integer, nullable=False)
    type_animal = Column(String(50), nullable=False)
    tarif = Column(Float, nullable=False)
    id_baladeur = Column(Integer, ForeignKey('baladeurs.id_baladeur'), nullable=False) 

    __table_args__ = (
        UniqueConstraint('activite', 'creneau', 'id_baladeur', name='_activite_creneau_baladeur_uc'),
        CheckConstraint('nombre_animaux BETWEEN 1 AND 7', name='ck_nombre_animaux'),
        CheckConstraint('tarif >= 0', name='ck_tarif_positif'),
    )

    baladeur = relationship("Baladeur", back_populates="activites")
    reservations = relationship("Reservation", back_populates="activite")


class Reservation(Base):
    __tablename__ = 'reservations'

    id_reservation = Column(Integer, primary_key=True, autoincrement=True)
    id_activite = Column(Integer, ForeignKey('activites.id_activite'), nullable=False)
    id_animal = Column(Integer, ForeignKey('animaux.id_animal'), nullable=False)
    statut_reservation = Column(String(50), default='en attente', nullable=False)

    __table_args__ = (
        UniqueConstraint('id_activite', 'id_animal', name='_activite_animal_uc'),
    )

    activite = relationship("Activite", back_populates="reservations")
    animal = relationship("Animal", back_populates="reservations")


# Activite_realise
class ActiviteRealisee(Base):
    __tablename__ = 'activites_realisees'

    id_activite_realisee = Column(Integer, primary_key=True, autoincrement=True)
    id_reservation = Column(Integer, ForeignKey('reservations.id_reservation'), unique=True, nullable=False)
    date_realisation = Column(String(50), nullable=False)
    montant = Column(Float, nullable=False)

    reservation = relationship("Reservation")




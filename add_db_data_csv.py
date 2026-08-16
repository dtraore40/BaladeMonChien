# add_db_data_csv.py : contient la fonction pour ajouter des données à la base de données à partir d'un fichier CSV

from sqlalchemy.orm import sessionmaker
from models import Base, Utilisateur, Proprietaire, Baladeur, Animal, Activite, Reservation, TypeUtilisateur
import csv
from werkzeug.security import generate_password_hash

def add_csv_data(engine, csv_path):
    Session = sessionmaker(bind=engine)
    session = Session()

    try:
        with open(csv_path, newline='', encoding='utf-8-sig') as fichier:
            reader = csv.DictReader(fichier, delimiter=';')

            for ligne in reader:
                # Création de l'utilisateur
                print("Colonnes détectées :", ligne.keys())
                utilisateur = Utilisateur(
                    id_utilisateur=ligne['id_utilisateur'],
                    email=ligne['email'],
                    mot_de_passe_hash=generate_password_hash(ligne['mot_de_passe']),
                    type_utilisateur=TypeUtilisateur(ligne['type_utilisateur'])
                )
                session.add(utilisateur)
                session.flush()

                # Propriétaire + Animal
                if ligne['type_utilisateur'] == 'proprietaire':
                    proprio = Proprietaire(
                        nom_proprio=ligne['nom_proprio'],
                        prenom_proprio=ligne['prenom_proprio'],
                        localisation_proprio=ligne['localisation_proprio'],
                        id_utilisateur_fk=ligne['id_utilisateur'] 
                    )
                    session.add(proprio)
                    session.flush() 

                    if ligne['nom_animal'] and ligne['type_animal']:
                        animal = Animal(
                            nom_animal=ligne['nom_animal'],
                            type_animal=ligne['type_animal'],
                            id_proprio=proprio.id_proprio
                        )
                        session.add(animal)

                # Baladeur + Activité
                elif ligne['type_utilisateur'] == 'baladeur':
                    baladeur = Baladeur(
                        nom_baladeur=ligne['nom_baladeur'],
                        prenom_baladeur=ligne['prenom_bladeur'],
                        localisation_baladeur=ligne['localisation_bladeur'],
                        id_utilisateur_fk=ligne['id_utilisateur']
                    )
                    session.add(baladeur)
                    session.flush()

                    if ligne['activite'] and ligne['creneau']:
                        activite = Activite(
                            activite=ligne['activite'],
                            creneau=ligne['creneau'],
                            nombre_animaux=int(ligne['nombre_animaux']),
                            tarif=float(ligne['tarif']),
                            type_animal=ligne['type_animal_activite'],
                            id_baladeur=baladeur.id_baladeur
                        )
                        session.add(activite)

        session.commit()
        print("Base de données remplie avec succès.")
    except Exception as e:
        session.rollback()
        print(" Erreur :", e)
    finally:
        session.close()



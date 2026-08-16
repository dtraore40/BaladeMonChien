# create_db.py : crée la base de données et les tables à partir des modèles SQLAlchemy, puis initialise la base avec les données du fichier CSV grâce à la fonction add_csv_data().

from sqlalchemy import create_engine
from config import DB_CONFIG
from models import Base
import pymysql 
import mysql
from add_db_data_csv import add_csv_data

def create_db():
    try:
        db_url = f"mysql+mysqlconnector://{DB_CONFIG['user']}:{DB_CONFIG['password']}@{DB_CONFIG['host']}:{DB_CONFIG['port']}/{DB_CONFIG['db']}"
        print("\n", "Connextion à la base de données...")
        engine = create_engine(db_url)
        print("\n", "Connextion à la base de données réussie!")
        Base.metadata.drop_all(engine)
        print("\n", "Création des tables... ")
        Base.metadata.create_all(engine, checkfirst=True) # Crée les tables si elle n'existent pas déjà
        print("\n", "Création des tables réussie!", "\n")
        
        print("\n", "Initialisation de la base... ")
        add_csv_data(engine, "data/data_init.csv")        # Initialiser la base de donnée avec les données csv
        print("\n", "Données enregistrées !", "\n")
    except Exception as e:
        print('Exception ', e)

    finally:
        if engine:
            engine.dispose() # Ferme toutes les connexions du pool
            print("Fin! Connexion fermée.")

create_db()




            
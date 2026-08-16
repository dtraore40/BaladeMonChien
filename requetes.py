# requetes.py : contient les fonctions pour interagir avec la base de données MySQL sans l'interface web, telles que l'inscription, la connexion, l'ajout d'animaux et d'activités, et la recherche de baladeurs disponibles

import pymysql 
from config import DB_CONFIG
from werkzeug.security import generate_password_hash


# Vérifier si l'utilisateur existe ou pas et récupérer son type de compte
def existe_user(cursor, id_utilisateur):
    query = """
        SELECT type_utilisateur
        FROM utilisateurs
        WHERE id_utilisateur = %s;
    """
    cursor.execute(query, (id_utilisateur,))
    result = cursor.fetchone()
    if result:
        return result[0]
    else:
        return None


# S'inscrire (ajouter un utilisateur: propriétaire ou baladeur)
def add_utilisateur(cursor):
    id_utilisateur = input("Choisir un identifiant utilisateur: ")
    if id_utilisateur in ("x", "X"):
        return None
    else:
        res = existe_user(cursor, id_utilisateur)
        if res:
            print("Cet indentifiant existe déjà! Veuillez choisir un autre. ")
            add_utilisateur(cursor)
        else:
            email = input("Email: ")
            nom = input("Nom: ")
            prenom = input("Prénom: ") 
            localisation = input("Localisation: ") 
            mot_de_passe_hash = generate_password_hash(input("Mot de passe: "))
            type_utilisateur = input("Catégorie utilisateur (1 pour Propriétaire, autre pour Baladeur): ")

            # Definition du type utilisateur
            type_utilisateur_str = "Propriétaire" if type_utilisateur == "1" else "Baladeur"

            # Insertion dans la table utilisateur
            query_utilisateur = """
                INSERT INTO utilisateurs (id_utilisateur, email, mot_de_passe_hash, type_utilisateur) 
                VALUES (%s, %s, %s, %s);
            """
            cursor.execute(query_utilisateur, (id_utilisateur, email, mot_de_passe_hash, type_utilisateur_str))
            db.commit()

            # Si l'utilisateur est un propriétaire, on ajoute à la table proprietaire
            if type_utilisateur_str == "Propriétaire":
                query_proprio = """
                    INSERT INTO proprietaires (nom_proprio, prenom_proprio, localisation_proprio, id_utilisateur_fk)
                    VALUES (%s, %s, %s, %s);
                """
                cursor.execute(query_proprio, (nom, prenom, localisation, id_utilisateur))
                db.commit()
            # Si l'utilisateur est un baladeur, on ajoute à la table baladeur
            else:
                query_proprio = """
                    INSERT INTO baladeurs (nom_baladeur, prenom_baladeur, localisation_baladeur, id_utilisateur_fk)
                    VALUES (%s, %s, %s, %s);
                """
                cursor.execute(query_proprio, (nom, prenom, localisation, id_utilisateur))
                db.commit()
            print("Inscription réussie! ")


# Se connecter
def connexion(cursor):
    id_utilisateur = input("Entrez votre identifiant utilisateur : ")
    if id_utilisateur in ("x", "X"):
        return None
    else:
        result = existe_user(cursor, id_utilisateur) # Vérifier que l'utilisateur existe
        if result:
            type_utilisateur = result
            print("Connexion réussie! ")
            print("Bienvenue,", id_utilisateur)
            print("Type de compte :", type_utilisateur)
            return (id_utilisateur, type_utilisateur)
        else:
            print("Aucun utilisateur trouvé avec cet identifiant! Veuillez réessayer. ")
            return "retry"


# Ajouter un animal
def add_animal(cursor):
    res = connexion(cursor)
    if not res:
        print("Retour au menu")
        return None
    elif res == "retry":
        add_animal(cursor)
    else:
        type_utilisateur = res[1]
        id_utilisateur = res[0]

        if type_utilisateur == 'baladeur':
            print("Aucun propriétaire trouvé pour cet identifiant utilisateur! ")
            print("Ce compte est de type baladeur et ne peut pas ajouter d'animaux! Veuillez vous connectez à un compte propriétaire. ")
            add_animal(cursor)
        elif type_utilisateur == 'proprietaire':
            # récupérer l'id_proprio à partir de id_utilisateur
            query_proprio = """
                SELECT p.id_proprio 
                FROM proprietaires p
                JOIN utilisateurs u ON p.id_utilisateur_fk = u.id_utilisateur
                WHERE u.id_utilisateur = %s;
            """
            cursor.execute(query_proprio, (id_utilisateur,))
            result = cursor.fetchone()

            if result:
                id_proprio = result[0]
                print("Vous pouvez ajouter un animal. ")
                nom_animal = input("Nom de l'animal : ")
                type_animal = input("Type d'animal (ex: 1 pour Chien, autre pour Chat) : ")
                type_animal = "Chien" if type_animal == "1" else "Chat"

                # Requête pour insérer un animal
                query_insert = """
                    INSERT INTO animaux (nom_animal, type_animal, id_proprio)
                    VALUES (%s, %s, %s);
                """
                cursor.execute(query_insert, (nom_animal, type_animal, id_proprio))
                db.commit()
                print("Animal ajouté avec succès !")
            else:
                print("Aucun id_proprio trouvé pour cet identifiant utilisateur! ")


# Ajouter une activité
def add_activite(cursor):
    res = connexion(cursor)
    if not res:
        print("Retour au menu")
        return None
    elif res == "retry":
        add_activite(cursor)
    else:
        type_utilisateur = res[1]
        id_utilisateur = res[0]

        if type_utilisateur == 'proprietaire':
            print("Aucun baladeur trouvé pour cet identifiant utilisateur! ")
            print("Ce compte est de type propriétaire et ne peut pas ajouter d'activités! Veuillez vous connectez à un compte baladeur. ")
            add_activite(cursor)
        elif type_utilisateur == 'baladeur':
            # récupérer l'id_baladeur à partir de id_utilisateur
            query_baladeur = """
                SELECT b.id_baladeur
                FROM baladeurs b
                JOIN utilisateurs u ON b.id_utilisateur_fk = u.id_utilisateur
                WHERE u.id_utilisateur = %s;
            """
            cursor.execute(query_baladeur, (id_utilisateur,))
            result = cursor.fetchone()

            if result:
                id_baladeur = result[0]
                print("Vous pouvez ajouter une activité. ")

                activite = input("Type d'activité (1 pour Balade ou autre pour Garde) : ")
                creneau = input("Créneau (1=Matin ou autre pour Après-midi) : ")
                nombre_animaux = int(input("Nombre d'animaux : "))
                type_animal = input("Type d'animal (1=Chien ou autre pour Chat) : ")
                tarif = int(input("Tarif (€) : "))
                
                activite = "Balade" if activite == "1" else "Garde"
                creneau = "Matin" if creneau == "1" else "Après-midi"
                type_animal = "Chien" if type_animal == "1" else "Chat"

                # Requête pour insérer une activité
                query_insert = """
                    INSERT INTO activites (activite, creneau, nombre_animaux, type_animal, tarif, id_baladeur)
                    VALUES (%s, %s, %s, %s, %s, %s);
                """
                cursor.execute(query_insert, (activite, creneau, nombre_animaux, type_animal, tarif, id_baladeur))
                db.commit()
                print("Activité ajouté avec succès !")
            else:
                print("Aucun id_baladeur trouvé pour cet identifiant utilisateur! ")


# Trouver des baladeurs disponibles à un crénaux pour ses animaux
def found_dispo_baladeurs(cursor):
    res = connexion(cursor)
    if not res:
        print("Retour au menu")
        return None
    elif res == "retry":
        found_dispo_baladeurs(cursor)
    else:
        type_utilisateur = res[1]
        id_utilisateur = res[0]

        if type_utilisateur != 'proprietaire':
            print("Seuls les propriétaires peuvent rechercher des activités pour leurs animaux.")
            return None

        # Saisir le type d'animal
        print('Entrez les options de recherche que vous souhaitez.')
        type_animal = input("Quel type d'animal ? (1 = Chien, autre = Chat) : ")
        type_animal = "Chien" if type_animal == "1" else "Chat"

        # Saisir le créneau souhaité
        creneau = input("Quel créneau ? (1 = Matin, autre = Après-midi) : ")
        creneau = "Matin" if creneau == "1" else "Après-midi"

        # Recherche des activités disponibles correspondant au type et au créneau
        query = """
            SELECT a.id_activite, a.activite, a.creneau, a.nombre_animaux, a.tarif,
                   b.nom_baladeur, b.prenom_baladeur, b.localisation_baladeur
            FROM activites a
            JOIN baladeurs b ON a.id_baladeur = b.id_baladeur
            WHERE a.type_animal = %s AND a.creneau = %s
            ORDER BY a.tarif ASC;
        """
        cursor.execute(query, (type_animal, creneau))
        resultats = cursor.fetchall()

        if resultats:
            print("\nActivités disponibles :\n")
            for i, row in enumerate(resultats, start=1):
                print(f"{i}. Baladeur : {row[5]} {row[6]} ({row[7]})")
                print(f"   Activité : {row[1]} | Créneau : {row[2]} | Tarif : {row[4]} € | Places dispo : {row[3]}")
                print("-" * 40)
        else:
            print("Aucune activité disponible trouvée pour ce créneau et ce type d'animal.")


# Voir la liste de ses animaux
def show_animaux(cursor):
    res = connexion(cursor)
    if not res:
        print("Retour au menu")
        return None
    elif res == "retry":
        show_animaux(cursor)
    else:
        id_utilisateur, type_utilisateur = res

        if type_utilisateur != 'proprietaire':
            print("Seuls les propriétaires peuvent consulter leurs animaux.")
            return

        # Récupérer l'id du propriétaire
        query_id = """
            SELECT id_proprio FROM proprietaires WHERE id_utilisateur_fk = %s;
        """
        cursor.execute(query_id, (id_utilisateur,))
        result = cursor.fetchone()

        if not result:
            print("Aucun propriétaire trouvé.")
            return

        id_proprio = result[0]

        # Requête pour afficher les animaux
        query_animaux = """
            SELECT id_animal, nom_animal, type_animal
            FROM animaux
            WHERE id_proprio = %s;
        """
        cursor.execute(query_animaux, (id_proprio,))
        animaux = cursor.fetchall()

        print("\n🐾 Vos animaux :\n")
        if animaux:
            for a in animaux:
                print(f"ID : {a[0]} | Nom : {a[1]} | Type : {a[2]}")
        else:
            print("Vous n'avez pas encore enregistré d'animaux.")


# Voir la liste de ses activiés
def show_activites(cursor):
    res = connexion(cursor)
    if not res:
        print("Retour au menu")
        return None
    elif res == "retry":
        show_activites(cursor)
    else:
        id_utilisateur, type_utilisateur = res

        if type_utilisateur != 'baladeur':
            print("Seuls les baladeurs peuvent consulter leurs activités.")
            return

        # Récupérer l'id du baladeur
        query_id = """
            SELECT id_baladeur FROM baladeurs WHERE id_utilisateur_fk = %s;
        """
        cursor.execute(query_id, (id_utilisateur,))
        result = cursor.fetchone()

        if not result:
            print("Aucun baladeur trouvé.")
            return

        id_baladeur = result[0]

        # 1 Activités disponibles
        print("\n Activités disponibles :\n")
        query_dispo = """
            SELECT id_activite, activite, creneau, type_animal, nombre_animaux, tarif
            FROM activites
            WHERE id_baladeur = %s
            ORDER BY creneau;
        """
        cursor.execute(query_dispo, (id_baladeur,))
        activites = cursor.fetchall()

        if activites:
            for act in activites:
                print(f"Activité : {act[1]} | Créneau : {act[2]} | Type : {act[3]} | Nombre animaux : {act[4]} | Tarif : {act[5]} €")
                print("-" * 40)
        else:
            print("Aucune activité disponible trouvée.")

        # 2️ Activités réalisées
        print("\n Activités réalisées :\n")
        query_realisees = """
            SELECT ar.date_realisation, ar.montant, a.activite, a.creneau
            FROM activites_realisees ar
            JOIN reservations r ON ar.id_reservation = r.id_reservation
            JOIN activites a ON r.id_activite = a.id_activite
            WHERE a.id_baladeur = %s
            ORDER BY ar.date_realisation DESC;
        """
        cursor.execute(query_realisees, (id_baladeur,))
        realisations = cursor.fetchall()

        if realisations:
            total = sum(row[1] for row in realisations)
            print(f"Revenu total : {total} €\n")
            for row in realisations:
                print(f"Activité : {row[2]} | Créneau : {row[3]} | Date : {row[0]} | Montant : {row[1]} €")
        else:
            print("Aucune activité réalisée pour le moment.")
            print("Revenu total : 0 €")


try:
    
    db = pymysql.connect(
        host=DB_CONFIG["host"],
        port=DB_CONFIG["port"],
        user=DB_CONFIG["user"],
        password=DB_CONFIG["password"],
        db=DB_CONFIG["db"]
    )
    
    print("\n", "Connextion à la base de données réussie!")
    
    cursor = db.cursor()

    rep = "a"
    while rep not in ("1", "2", "3", "4", "5", "6", "x", "X"):
        print("")
        print("Menu :   Entrez 1, 2, ou 3 et x pour quiter")
        print("1: S'inscrire (ajouter un utilisateur: propriétaire ou baladeur)")
        print("2: Ajouter un animal")
        print("3: Ajouter une activité")
        print("4: Trouver un baladeur (une activité) pour ses animaux")
        print("5: Voir mes animaux (propriétaire)")
        print("6: Voir mes activités (baladeur)")

        print("")
        print("x: quiter")
        print("")

        rep=input("Choisez une option: ")
        if rep=="1":
            print("Première requête : un propriétaire ou un baladeur veut s'inscrire: ")
            add_utilisateur(cursor)
            print("opération terminée! ")
            rep="a"
    
        if rep=="2":
            print("Deuxième requête : un propriétaire veut ajouter un animal: ")
            add_animal(cursor)
            print("opération terminée! ")
            rep="a"

        if rep=="3":
            print("Troisième requête : un baladeur veut ajouter une activité: ")
            add_activite(cursor)
            print("opération terminée! ")
            rep="a"
        if rep=="x":
            print("A Bientôt! ")
        
        if rep == "4":
            print("Quatrième requête : un propriétaire veut trouver un baladeur (une activité) disponible :")
            found_dispo_baladeurs(cursor)
            print("Opération terminée!")
            rep = "a"

        if rep == "5":
            print("Cinquième requête : voir les animaux d'un propriétaire.")
            show_animaux(cursor)
            rep = "a"

        if rep == "6":
            print("Sixième requête : voir les activités d'un baladeur.")
            show_activites(cursor)
            rep = "a"


except db.Error as e:
    print("Exception détectée : ", e)  


finally:
    if db.open == True:
        db.close()
    print("\n","La connexion a la base de données a été fermée!")


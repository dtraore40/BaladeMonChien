# 🐕 BaladeMonChien

> Plateforme web de mise en relation entre propriétaires d'animaux et baladeurs.

Projet académique réalisé en 2025 dans le cadre du module **Gestion de données**.


## 📌 Présentation

**BaladeMonChien** est une application web permettant de mettre en relation :

- 🐾 des **propriétaires**, qui peuvent enregistrer leurs animaux, rechercher des activités et effectuer des réservations ;
- 🚶 des **baladeurs**, qui peuvent proposer des activités de balade ou de garde et gérer les réservations associées.

L'application utilise une base de données **MySQL** et une architecture web basée sur **Flask** et **SQLAlchemy**.

Le projet va au-delà du cahier des charges initial, qui prévoyait principalement une exploitation de la base de données en ligne de commande, en proposant également une interface web complète.

---

## 🛠️ Technologies utilisées

- **Python** — langage principal
- **Flask** — framework web
- **SQLAlchemy** — ORM et gestion de la base de données
- **MySQL** — système de gestion de base de données
- **PyMySQL** — connexion Python / MySQL
- **Jinja2** — génération des pages HTML
- **HTML / CSS / Bootstrap** — interface utilisateur
- **JavaScript** — interactions côté client
- **python-dotenv** — gestion des variables d'environnement
- **Werkzeug** — sécurité et hachage des mots de passe

---

## ✨ Fonctionnalités principales

### 👤 Utilisateurs

- Inscription propriétaire / baladeur
- Connexion et déconnexion
- Gestion des sessions
- Mots de passe sécurisés par hachage
- Réinitialisation du mot de passe par e-mail

### 🐾 Propriétaires

- Gestion de leurs animaux
- Recherche d'activités
- Consultation des informations des baladeurs
- Réservation d'une activité pour un animal
- Consultation des réservations
- Suivi du statut des réservations

### 🚶 Baladeurs

- Gestion de leur profil
- Création et suppression d'activités
- Définition :
  - du type d'activité ;
  - du type d'animal accepté ;
  - du créneau ;
  - du nombre maximal d'animaux ;
  - du tarif.
- Consultation des réservations
- Confirmation d'une réservation
- Validation d'une activité réalisée
- Suivi des revenus

### 📅 Réservations

Le système vérifie notamment :

- que l'animal appartient au propriétaire connecté ;
- que le type d'animal correspond à l'activité ;
- qu'il n'existe pas de conflit de créneau ;
- que la capacité maximale de l'activité n'est pas dépassée ;
- que le baladeur connecté est bien propriétaire de l'activité qu'il gère.

---

## 🏗️ Architecture du projet

```text
BaladeMonChien/
├── data/                     # Données d'initialisation fictives
├── routes/                   # Routes de l'application
├── static/                   # CSS, JavaScript et ressources statiques
├── templates/                # Templates HTML/Jinja2
├── utils/                    # Fonctions utilitaires
├── .env.example              # Exemple de configuration
├── .gitignore
├── app.py                    # Point d'entrée de l'application Flask
├── config.py                 # Configuration de l'application
├── extensions.py             # Extensions utilisées par l'application
├── create_db.py              # Création et initialisation de la BDD
├── add_db_data_csv.py        # Fonction d'import des données CSV dans la BDD
├── models.py                 # Modèles SQLAlchemy
├── requetes.py               
├── requirements.txt          # Dépendances Python
└── README.md
```

---

## 🗄️ Base de données

La base de données est gérée avec MySQL et SQLAlchemy.

Structure simplifiée :

```text
                    ┌─────────────────┐
                    │   Utilisateur   │
                    └────────┬────────┘
                             │
                  ┌──────────┴──────────┐
                  │                     │
                  ▼                     ▼
        ┌─────────────────┐   ┌─────────────────┐
        │  Propriétaire   │   │    Baladeur     │
        └────────┬────────┘   └────────┬────────┘
                 │                     │
                 ▼                     ▼
        ┌─────────────────┐   ┌─────────────────┐
        │     Animal      │   │    Activité     │
        └────────┬────────┘   └────────┬────────┘
                 │                     │
                 └──────────┬──────────┘
                            ▼
                   ┌─────────────────┐
                   │   Réservation   │
                   └────────┬────────┘
                            │
                            ▼
                   ┌─────────────────┐
                   │Activité réalisée│
                   └─────────────────┘
```

Les principales relations sont :

- un utilisateur possède un type de compte ;
- un propriétaire peut posséder plusieurs animaux ;
- un baladeur peut proposer plusieurs activités ;
- une activité peut faire l'objet de plusieurs réservations ;
- une réservation concerne un animal ;
- une activité réalisée est associée à une réservation.

---

## 🚀 Installation et démarrage

### 1. Récupérer le projet

```bash
git clone <URL_DU_DEPOT>
cd BaladeMonChien
```

### 2. Créer l'environnement virtuel

#### Windows

```bash
python -m venv .venv
.venv\Scripts\activate
```

#### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer l'environnement

Créer un fichier `.env` à partir de `.env.example` et renseigner les paramètres MySQL :

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=mot_de_passe
MYSQL_DB=balademonchien
SECRET_KEY=une_cle_secrete
```

### 5. Initialiser la base de données

Vérifier que `data/data_init.csv` est présent, puis exécuter :

```bash
python create_db.py
```

Le script crée la base de données, les tables et importe les données initiales depuis `data/data_init.csv` (données fictives).


### 6. Démarrer l'application

```bash
python app.py
```

L'application est ensuite accessible à l'adresse indiquée par Flask.


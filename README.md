# 🚀 INTIC CONGO DIGITAL HUB — Plateforme & Console d'Administration

Bienvenue sur la plateforme **INTIC CONGO DIGITAL HUB**, développée avec le framework **Django**. Ce document détaille l'architecture du projet, le système de gestion des données et le fonctionnement du système de rôles.

---

## 📋 Sommaire
1. [Architecture & Gestion des Données avec Django](#1-architecture--gestion-des-données-avec-django)
2. [Comment Visualiser et Explorer les Données](#2-comment-visualiser-et-explorer-les-données)
3. [Système de Rôles (Attribution & Gestion)](#3-système-de-rôles-attribution--gestion)
4. [Lancer et Exécuter le Projet](#4-lancer-et-exécuter-le-projet)
5. [Arborescence des Fichiers Clés](#5-arborescence-des-fichiers-clés)

---

## 1. Architecture & Gestion des Données avec Django

Django utilise le patron de conception **MVT** (*Modèle - Vue - Template*) pour structurer le code et manipuler les données :

```
             ┌─────────────────────────────────────────────────────────┐
             │                     NAVIGATEUR                          │
             └──────────────────────────┬──────────────────────────────┘
                                        │ Requête HTTP (URL)
                                        ▼
             ┌─────────────────────────────────────────────────────────┐
             │                   URLS (Routage)                        │
             │           config/urls.py & app/urls.py                  │
             └──────────────────────────┬──────────────────────────────┘
                                        │ Déclenche
                                        ▼
             ┌─────────────────────────────────────────────────────────┐
             │                  VUES (Logique Python)                  │
             │            views.py (Traite les calculs)                │
             └─────────────┬─────────────────────────────▲─────────────┘
                           │                             │
       Demande de données  │  Données                    │ Envoie les données
       (Requête ORM)       │  retournées                 │ dans le contexte
                           ▼                             │
    ┌──────────────────────────────┐          ┌──────────┴─────────────┐
    │     MODÈLES (ORM Django)     │          │        TEMPLATES       │
    │     accounts/models.py       │          │     Fichiers HTML      │
    │  Table User + UserProfile    │          │  Affichage navigateur  │
    └──────────────┬───────────────┘          └────────────────────────┘
                   │
                   │ Traduction SQL automatique
                   ▼
    ┌──────────────────────────────┐
    │     BASE DE DONNÉES          │
    │        db.sqlite3            │
    └──────────────────────────────┘
```

### Le rôle de l'ORM (Object-Relational Mapping)
Au lieu d'écrire des requêtes SQL manuelles (`SELECT * FROM ...`), Django permet de manipuler la base de données directement en Python :

- **Créer un utilisateur** :
  ```python
  from django.contrib.auth.models import User
  user = User.objects.create_user(username="jean", email="jean@intic.cd", password="SecretPassword123")
  ```
- **Récupérer tous les membres actifs** :
  ```python
  membres_actifs = User.objects.filter(is_active=True)
  ```
- **Compter le total des utilisateurs** :
  ```python
  total = User.objects.count()
  ```

### Le modèle de données utilisateur (`UserProfile`)
Dans `accounts/models.py`, nous avons étendu le modèle de compte par défaut de Django avec `UserProfile` pour associer des données spécifiques et le système de rôles :
- **`user`** : Lien direct un-à-un (`OneToOneField`) avec l'utilisateur Django.
- **`role`** : Rôle attribué (Admin, Coordinateur, Formateur, Communication, Membre, Étudiant).
- **`telephone`** : Numéro WhatsApp / contact direct.
- **`departement`** : Pôle technique ou filière d'études.
- **`created_at` / `updated_at`** : Traçabilité des dates.

---

## 2. Comment Visualiser et Explorer les Données

Il existe **4 manières différentes** d'observer et de manipuler vos données :

### Méthode 1 : Le Dashboard d'Administration personnalisé (Recommandé)
- **URL** : [http://127.0.0.1:8000/administration/](http://127.0.0.1:8000/administration/)
- **Fonctionnalités** :
  - Métriques clés en temps réel (total membres, membres actifs, inactifs, taux d'activité).
  - Graphiques dynamiques (Évolution des inscriptions, répartition par rôle en Donut).
  - Répertoire des membres filtrable avec recherche instantanée.
  - Page dédiée pour ajouter un nouveau membre avec son rôle : [http://127.0.0.1:8000/administration/membres/ajouter/](http://127.0.0.1:8000/administration/membres/ajouter/)

### Méthode 2 : L'interface Django Admin (Interface native complète)
- **URL** : [http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)
- **Fonctionnalités** :
  - Visualisation brute de toutes les tables (`Users`, `Groupes`, `Profils`, `Sessions`).
  - Modification, blocage ou suppression des données avec journalisation des actions.

### Méthode 3 : Le Terminal Interactif (Django Shell)
Idéal pour tester ou interroger la base directement en ligne de commande :
```powershell
.\venv\Scripts\python.exe manage.py shell
```
Puis exécuter du code Python :
```python
from django.contrib.auth.models import User
from accounts.models import UserProfile

# Lister tous les utilisateurs et leurs rôles
for u in User.objects.select_related('profile'):
    print(f"ID: {u.id} | Nom: {u.username} | Rôle: {u.profile.get_role_display()} | Actif: {u.is_active}")
```

### Méthode 4 : Directement dans le fichier SQLite (`db.sqlite3`)
Le fichier physique `db.sqlite3` situé à la racine du projet contient l'intégralité de vos données. Vous pouvez l'ouvrir avec des outils gratuits tels que :
- **DB Browser for SQLite** ([sqlitebrowser.org](https://sqlitebrowser.org/))
- L'extension VS Code / Antigravity : **SQLite Viewer**.

---

## 3. Système de Rôles (Attribution & Gestion)

Le projet intègre un système de rôles prêt à accueillir la définition de vos permissions :

| Code Rôle | Intitulé Affiché | Description & Utilisation |
| :--- | :--- | :--- |
| `ADMIN` | **Administrateur (Superviseur)** | Accès complet au dashboard d'administration et à la gestion du Hub. |
| `COORDINATEUR` | **Coordinateur de Projets** | Responsable de l'incubateur, des initiatives et des projets tech. |
| `FORMATEUR` | **Formateur / Encadreur** | Gestion des sessions d'apprentissage, ateliers et encadrement. |
| `COMMUNICATION` | **Chargé de Communication** | Animation des actualités, réseaux et messages du site public. |
| `MEMBRE` | **Membre Adhérent** | Membre standard de la communauté INTIC CONGO. |
| `ETUDIANT` | **Étudiant / Stagiaire** | Apprenant participant aux formations ou stages du Hub. |

### Comment ajouter un membre avec un rôle ?
1. Rendez-vous sur **Dashboard Admin** > **+ Ajouter un Membre** (`/administration/membres/ajouter/`).
2. Remplissez l'identifiant, l'e-mail et le mot de passe.
3. Choisissez le rôle dans le menu déroulant.
4. Cliquez sur **Enregistrer** : le compte est immédiatement créé et le profil associé est généré automatiquement.

---

## 4. Lancer et Exécuter le Projet

### 1. Activer l'environnement virtuel et lancer le serveur
Dans un terminal PowerShell :
```powershell
.\venv\Scripts\python.exe manage.py runserver
```

### 2. Accès aux pages principales
- **Page d'Accueil Publique** : [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Connexion Sécurisée** : [http://127.0.0.1:8000/comptes/connexion/](http://127.0.0.1:8000/comptes/connexion/)
- **Inscription Publique** : [http://127.0.0.1:8000/comptes/inscription/](http://127.0.0.1:8000/comptes/inscription/)
- **Dashboard d'Administration** : [http://127.0.0.1:8000/administration/](http://127.0.0.1:8000/administration/)
- **Gestion des Membres** : [http://127.0.0.1:8000/administration/membres/](http://127.0.0.1:8000/administration/membres/)
- **Ajout d'un Membre avec Rôle** : [http://127.0.0.1:8000/administration/membres/ajouter/](http://127.0.0.1:8000/administration/membres/ajouter/)

### 3. Compte administrateur configuré
- **Identifiant** : `Vayle`
- Possède les privilèges `Super Administrateur` et `Staff`.

---

## 5. Déploiement sur Render

Le fichier `render.yaml` génère automatiquement la variable `SECRET_KEY` lors de la création du service. Pour un déploiement depuis un environnement existant, ajoutez aussi manuellement cette variable dans **Environment** :

```text
SECRET_KEY=<une chaîne aléatoire longue>
DEBUG=False
```

La variable `RENDER_EXTERNAL_HOSTNAME` est automatiquement détectée par Django pour autoriser le domaine du service.

---

## 6. Arborescence des Fichiers Clés

```text
INTIC_HUB/
│
├── accounts/                     # Gestion des comptes et profils
│   ├── models.py                 # UserProfile et choix des rôles
│   ├── views.py                  # Connexion, Déconnexion, Inscription
│   └── admin.py                  # Intégration du profil dans Django Admin
│
├── administration/               # Console de gestion & Back-office
│   ├── urls.py                   # Routes du dashboard et des membres
│   └── views.py                  # Vues admin_dashboard, manage_members, add_member
│
├── members/                      # Espace réservé aux membres connectés
│   ├── urls.py
│   └── views.py
│
├── public/                       # Site vitrine (Accueil, À propos, Actualités, Contact)
│   ├── urls.py
│   └── views.py
│
├── config/                       # Configuration globale du projet Django
│   ├── settings.py               # Paramètres, BDD, applications installées
│   └── urls.py                   # Routeur central
│
├── static/
│   └── images/
│       └── logo.png              # Logo officiel INTIC CONGO
│
├── templates/                    # Gabarits HTML
│   ├── base.html                 # Gabarit du site public
│   ├── accounts/                 # Templates login.html et register.html
│   └── administration/
│       ├── base_admin.html       # Gabarit maître Back-office (Sidebar bordeaux)
│       ├── dashboard.html        # Dashboard principal (Maquette INTIC)
│       ├── members.html          # Répertoire des membres
│       └── add_member.html       # Formulaire d'ajout avec rôle
│
├── db.sqlite3                    # Base de données locale SQLite
├── manage.py                     # Script d'exécution Django
└── README.md                     # Documentation complète
```

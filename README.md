# 🍽️ Restaurant ENSPY — Système de Gestion de Restaurant

Application web de gestion de restaurant développée avec **Django 5.2** et **MySQL 8.x**.  
Projet universitaire — **Groupe 6 ENSPY**, Yaoundé, Cameroun.

---

## 📋 Table des matières

- [Installation](#-installation)
- [Lancement](#-lancement)
- [Pages publiques](#-pages-publiques)
- [Connexion par rôle](#-connexion-par-rôle)
- [Fonctionnalités par rôle](#-fonctionnalités-par-rôle)
- [Création des comptes](#-création-des-comptes)
- [Structure du projet](#-structure-du-projet)

---

## 🚀 Installation

```bash
# 1. Cloner le projet
git clone <url-du-repo>
cd ksm/restaurant

# 2. Créer et activer l'environnement virtuel
python3 -m venv venv
source venv/bin/activate          # Linux/Mac
# venv\Scripts\activate           # Windows

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Configurer la base de données MySQL
#    Créer la base de données :
mysql -u root -p -e "CREATE DATABASE restaurant_enspy CHARACTER SET utf8mb4;"

# 5. Appliquer les migrations
python manage.py migrate

# 6. Charger les données initiales (si disponible)
python manage.py seed_data

# 7. Créer un super-administrateur
python manage.py createsuperuser
```

---

## ▶️ Lancement

```bash
source venv/bin/activate
python manage.py runserver
```

L'application est accessible à : **http://localhost:8000/**

---

## 🌐 Pages publiques

Ces pages sont accessibles par **tout le monde** sans connexion :

| Page | URL | Description |
|------|-----|-------------|
| **Page d'accueil (Landing)** | `http://localhost:8000/` | Page de bienvenue avec présentation du restaurant, aperçu du menu, et section réservation |
| **Menu en ligne** | `http://localhost:8000/client/menu/` | Parcourir les plats disponibles par catégorie |
| **Inscription client** | `http://localhost:8000/client/register/` | Créer un compte client pour commander en ligne |
| **Connexion client** | `http://localhost:8000/client/login/` | Se connecter à l'espace client |

> **💡 Pour accéder à la page de bienvenue :** Ouvrir simplement `http://localhost:8000/` dans le navigateur.

---

## 🔐 Connexion par rôle

### 👤 Client (visiteur qui commande en ligne)

| Étape | Action |
|-------|--------|
| 1 | Aller sur `http://localhost:8000/client/register/` |
| 2 | Remplir le formulaire (prénom, nom, email, téléphone, mot de passe) |
| 3 | Après inscription, vous êtes redirigé vers la page de connexion |
| 4 | Se connecter sur `http://localhost:8000/client/login/` |
| 5 | Accès à l'espace client : menu, panier, commandes, réservations |

### 👨‍💼 Personnel du restaurant (staff)

Tous les membres du personnel se connectent via la **même page** :

| Étape | Action |
|-------|--------|
| 1 | Aller sur `http://localhost:8000/accounts/login/` |
| 2 | Entrer le nom d'utilisateur et mot de passe fournis par l'administrateur |
| 3 | Vous êtes redirigé automatiquement vers **votre tableau de bord** selon votre rôle |

> **⚠️ Important :** Les comptes staff sont créés par l'**Administrateur** depuis son dashboard. Un membre du personnel ne peut pas s'inscrire lui-même.

---

## 📊 Fonctionnalités par rôle

### 🔴 Administrateur (`ADMIN`)
- **URL :** `http://localhost:8000/dashboard/admin/`
- **Accès :** Connexion via `http://localhost:8000/accounts/login/`
- **Fonctionnalités :**
  - Dashboard avec graphiques interactifs (CA, commandes, plats populaires, occupation tables)
  - Gestion des utilisateurs (créer, modifier, supprimer)
  - Gestion complète des commandes, factures, tables
  - Gestion des plats, recettes, ingrédients, menus
  - Gestion des stocks et approvisionnements
  - Gestion des employés (RH)
  - Gestion des livraisons et véhicules
  - Accès à l'admin Django (`/admin/`)

### 🟠 Directeur (`DIRECTEUR`)
- **URL :** `http://localhost:8000/dashboard/directeur/`
- **Accès :** Connexion via `http://localhost:8000/accounts/login/`
- **Fonctionnalités :**
  - Dashboard avec statistiques de performance
  - Supervision des commandes et du chiffre d'affaires
  - Consultation des rapports et factures

### 🟢 Gérant (`GERANT`)
- **URL :** `http://localhost:8000/dashboard/gerant/`
- **Accès :** Connexion via `http://localhost:8000/accounts/login/`
- **Fonctionnalités :**
  - Gestion opérationnelle du restaurant
  - Gestion des tables et réservations
  - Suivi des commandes et stocks

### 🔵 Serveur (`SERVEUR`)
- **URL :** `http://localhost:8000/dashboard/serveur/`
- **Accès :** Connexion via `http://localhost:8000/accounts/login/`
- **Fonctionnalités :**
  - Prise de commandes
  - Suivi des tables assignées
  - Gestion des factures

### 🟡 Cuisinier / Chef (`CUISINIER`)
- **URL :** `http://localhost:8000/dashboard/chef/`
- **Accès :** Connexion via `http://localhost:8000/accounts/login/`
- **Fonctionnalités :**
  - Gestion des tâches de cuisine
  - Consultation des commandes en cours
  - Gestion des recettes et plats

### 🟣 Client (`CLIENT`)
- **URL :** `http://localhost:8000/client/dashboard/`
- **Accès :** Inscription sur `http://localhost:8000/client/register/` puis connexion sur `http://localhost:8000/client/login/`
- **Fonctionnalités :**
  - Parcourir le menu et commander en ligne
  - Gérer le panier
  - Suivre ses commandes en temps réel
  - Télécharger les factures (PDF)
  - Réserver une table
  - Historique des commandes et réservations

---

## 👥 Création des comptes

### Comptes client
Les clients s'inscrivent **eux-mêmes** via `http://localhost:8000/client/register/`.

### Comptes staff
Les comptes du personnel sont créés par l'**Administrateur** :

1. Se connecter en tant qu'Administrateur
2. Menu **« Gestion des utilisateurs »** → **« Créer »**
3. Remplir le formulaire et sélectionner le rôle approprié
4. Communiquer les identifiants au nouvel employé

### Super-administrateur (premier compte)
```bash
python manage.py createsuperuser
```
Ce compte a accès à tout, y compris l'admin Django (`/admin/`).

---

## 📁 Structure du projet

```
restaurant/
├── accounts/          # Gestion des utilisateurs et authentification
├── client/            # Espace client (commandes en ligne, réservations)
├── commandes/         # Gestion des commandes, factures, tables, réservations
├── cuisine/           # Gestion des tâches de cuisine
├── dashboard/         # Tableaux de bord par rôle
├── livraisons/        # Gestion des livraisons et véhicules
├── produits/          # Gestion des plats, recettes, ingrédients, menus
├── rh/                # Ressources humaines (employés)
├── stocks/            # Gestion des stocks et approvisionnements
├── restaurant/        # Configuration Django (settings, urls)
├── templates/         # Templates HTML
├── static/            # CSS, images, logo
└── manage.py
```

---

## 🛠️ Technologies

| Composant | Technologie |
|-----------|-------------|
| Backend | Django 5.2 |
| Base de données | MySQL 8.x |
| Frontend | Bootstrap 5, HTML5, CSS3 |
| Graphiques | ApexCharts |
| PDF | ReportLab |
| Icônes | Material Icons |
| Polices | Google Fonts (Inter) |

---

## 📝 Résumé des URLs importantes

| URL | Description | Accès |
|-----|-------------|-------|
| `/` | Page d'accueil | Public |
| `/client/menu/` | Menu en ligne | Public |
| `/client/register/` | Inscription client | Public |
| `/client/login/` | Connexion client | Public |
| `/client/dashboard/` | Espace client | Client connecté |
| `/accounts/login/` | Connexion staff | Public |
| `/dashboard/` | Redirection auto vers le bon dashboard | Staff connecté |
| `/admin/` | Admin Django | Super-admin |

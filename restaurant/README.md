# 🍽 Restaurant ENSPY — Système de Gestion

> **Module :** Génie Logiciel — Django 4.2 + MySQL 8  
> **Groupe :** 6 | ENSPY 2025–2026  

Application web complète de gestion de restaurant avec Django 4.x et MySQL 8.x.

---

## ✅ Fonctionnalités

| Module | Description |
|--------|-------------|
| 🔐 Comptes & RBAC | Authentification + rôles (Admin, Directeur, Chef Cuisinier, Serveur, Caissier, Stock, Livreur) |
| 🍽 Produits | Plats, Recettes (avec formset ingrédients), Menus, Ingrédients |
| 📋 Commandes | Commandes (sur place / à livrer), Lignes, Statuts, Réservations, Tables |
| 💳 Factures | Génération PDF via ReportLab, historique paiements |
| 📦 Stocks | Inventaire temps-réel, ⚠️ alertes critiques, Mouvements, Fournisseurs, Approvisionnements |
| 👥 RH | Fiches Employés, Postes, Historique d'affectations |
| 🚚 Livraisons | Livraisons, Flotte de véhicules, Déplacements |
| 📊 Dashboard | KPIs + 3 graphiques Chart.js (CA/jour, Commandes/statut, Top plats) |

---

## 🚀 Installation rapide

### 1. Prérequis

```bash
Python >= 3.10
MySQL >= 8.0
pip install virtualenv
```

### 2. Environnement virtuel & dépendances

```bash
cd restaurant/
python -m venv venv
source venv/bin/activate          # Linux / macOS
# venv\Scripts\activate           # Windows

pip install -r requirements.txt
```

### 3. Base de données MySQL

```sql
CREATE DATABASE restaurant_enspy CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'resto_user'@'localhost' IDENTIFIED BY 'MotDePasse!';
GRANT ALL PRIVILEGES ON restaurant_enspy.* TO 'resto_user'@'localhost';
FLUSH PRIVILEGES;
```

### 4. Variables d'environnement

```bash
cp .env.example .env
# Éditez .env avec vos valeurs (DB_NAME, DB_USER, DB_PASSWORD, SECRET_KEY)
```

### 5. Migrations

```bash
python manage.py makemigrations accounts produits commandes stocks rh livraisons
python manage.py migrate
```

### 6. Données initiales (seed)

```bash
python manage.py seed_data
```

Crée automatiquement :
- 👤 **Superadmin :** `admin` / `Admin@2026!`
- 👥 Utilisateurs démo : `directeur`, `chef`, `serveur1`, `caissier1`, `stock1` / `Demo@2026!`
- 📦 8 catégories de plats
- 🪑 8 tables (salle + terrasse + VIP)
- 💼 8 postes RH

### 7. Lancer le serveur

```bash
python manage.py runserver
```

Accéder à : **http://localhost:8000**

---

## 🗂 Structure du projet

```
restaurant/
├── manage.py
├── requirements.txt
├── .env                          ← Variables d'environnement (à créer)
├── restaurant/                   ← Configuration principale
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── accounts/                     ← CustomUser + RBAC
├── produits/                     ← Plats, Recettes, Menus, Ingrédients
├── commandes/                    ← Commandes, Factures, Réservations
├── stocks/                       ← Stock, Fournisseurs, Approvisionnements
├── rh/                           ← Employés, Postes
├── livraisons/                   ← Livraisons, Véhicules
├── dashboard/                    ← Tableau de bord + Analytics
├── templates/                    ← Templates HTML (Bootstrap 5)
│   ├── base.html
│   ├── dashboard/
│   ├── commandes/
│   ├── produits/
│   ├── stocks/
│   ├── rh/
│   ├── livraisons/
│   └── accounts/
└── static/
    └── css/
        └── restaurant.css        ← Charte graphique personnalisée
```

---

## 👥 Rôles RBAC

| Rôle | Accès |
|------|-------|
| `administrateur` | Tout (+ gestion utilisateurs) |
| `directeur` | Tout sauf admin Django |
| `chef_cuisinier` | Produits, Commandes (lecture) |
| `serveur` | Commandes, Tables, Réservations |
| `caissier` | Factures, Commandes |
| `gestionnaire_stock` | Stocks, Fournisseurs, Approvs |
| `livreur` | Livraisons, Déplacements |

---

## 🛠 Technologies

- **Backend :** Django 4.2, Python 3.10+
- **Base de données :** MySQL 8.x (utf8mb4)
- **Frontend :** Bootstrap 5.3 + Google Material Icons + Inter font
- **Graphiques :** Chart.js 4.4
- **PDF :** ReportLab
- **Formulaires :** django-crispy-forms + crispy-bootstrap5
- **Auth :** AUTH_USER_MODEL personnalisé avec RBAC

---

## 📝 Interface d'administration

Accessible sur `/admin/` avec le compte **admin / Admin@2026!**

---

*ENSPY Groupe 6 — Yaoundé 2026*

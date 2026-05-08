#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_doc.py — Génère la documentation PDF complète du système de gestion de restaurant.
Lancer depuis le dossier restaurant/ : python generate_doc.py
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY
from reportlab.platypus import ListFlowable, ListItem
from datetime import datetime

# ─── Palette ────────────────────────────────────────────────────────────────
PRIMARY   = colors.HexColor('#1E3A5F')   # bleu marine
ACCENT    = colors.HexColor('#E8622A')   # orange
LIGHT_BG  = colors.HexColor('#F4F6F9')
BORDER    = colors.HexColor('#CBD5E1')
GREEN     = colors.HexColor('#16A34A')
RED       = colors.HexColor('#DC2626')
GRAY      = colors.HexColor('#64748B')
WHITE     = colors.white

OUTPUT = '/home/megane/ksm/restaurant/Documentation_Restaurant.pdf'

# ─── Styles ─────────────────────────────────────────────────────────────────
styles = getSampleStyleSheet()

def make_style(name, parent='Normal', **kw):
    return ParagraphStyle(name, parent=styles[parent], **kw)

S = {
    'title'    : make_style('DocTitle',   fontSize=32, textColor=WHITE,   alignment=TA_CENTER, spaceAfter=6,  fontName='Helvetica-Bold'),
    'subtitle' : make_style('DocSub',     fontSize=14, textColor=LIGHT_BG, alignment=TA_CENTER, spaceAfter=4,  fontName='Helvetica'),
    'h1'       : make_style('H1',         fontSize=18, textColor=PRIMARY,  spaceBefore=18, spaceAfter=8, fontName='Helvetica-Bold'),
    'h2'       : make_style('H2',         fontSize=13, textColor=ACCENT,   spaceBefore=12, spaceAfter=6, fontName='Helvetica-Bold'),
    'h3'       : make_style('H3',         fontSize=11, textColor=PRIMARY,  spaceBefore=8,  spaceAfter=4, fontName='Helvetica-Bold'),
    'body'     : make_style('Body',       fontSize=10, textColor=colors.HexColor('#1E293B'), spaceAfter=6, leading=15, alignment=TA_JUSTIFY),
    'small'    : make_style('Small',      fontSize=8,  textColor=GRAY,    spaceAfter=3),
    'caption'  : make_style('Caption',    fontSize=9,  textColor=GRAY,    alignment=TA_CENTER, spaceAfter=4, fontName='Helvetica-Oblique'),
    'code'     : make_style('Code',       fontSize=9,  fontName='Courier', textColor=PRIMARY, backColor=LIGHT_BG, spaceAfter=4),
    'toc'      : make_style('Toc',        fontSize=11, textColor=PRIMARY,  spaceAfter=4, leftIndent=12),
    'toc2'     : make_style('Toc2',       fontSize=10, textColor=GRAY,     spaceAfter=3, leftIndent=28),
    'label'    : make_style('Label',      fontSize=9,  textColor=WHITE,    fontName='Helvetica-Bold'),
}

def HR(color=BORDER, width=1):
    return HRFlowable(width='100%', thickness=width, color=color, spaceAfter=8, spaceBefore=4)

def section_box(text, color=PRIMARY):
    """Titre de section avec fond coloré."""
    data = [[Paragraph(f'<font color="white"><b>{text}</b></font>', S['h1'])]]
    t = Table(data, colWidths=[17*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), color),
        ('ROWPADDING', (0,0), (-1,-1), 8),
        ('LEFTPADDING', (0,0), (-1,-1), 12),
        ('ROUNDEDCORNERS', [4]),
    ]))
    return t

def info_table(rows, col_widths=None):
    col_widths = col_widths or [5*cm, 12*cm]
    data = []
    for k, v in rows:
        data.append([
            Paragraph(f'<b>{k}</b>', S['small']),
            Paragraph(str(v), S['body']),
        ])
    t = Table(data, colWidths=col_widths)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (0,-1), LIGHT_BG),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER),
        ('ROWPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING', (0,0), (-1,-1), 8),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    return t

def model_table(fields):
    """Tableau de description de modèle Django."""
    header = [
        Paragraph('<b>Champ</b>', S['label']),
        Paragraph('<b>Type</b>',  S['label']),
        Paragraph('<b>Description</b>', S['label']),
    ]
    data = [header]
    for row in fields:
        data.append([Paragraph(c, S['small']) for c in row])
    t = Table(data, colWidths=[4.5*cm, 4*cm, 8.5*cm])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('BACKGROUND', (0,1), (-1,-1), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT_BG]),
        ('GRID',       (0,0), (-1,-1), 0.4, BORDER),
        ('ROWPADDING', (0,0), (-1,-1), 5),
        ('LEFTPADDING',(0,0), (-1,-1), 6),
        ('VALIGN',     (0,0), (-1,-1), 'TOP'),
    ]))
    return t

def rbac_table():
    header = [Paragraph(f'<b>{h}</b>', S['label']) for h in
              ['Rôle', 'Dashboard', 'Produits', 'Commandes', 'Stocks', 'RH', 'Livraisons', 'Factures']]
    rows_data = [
        ('Administrateur', '✓','✓','✓','✓','✓','✓','✓'),
        ('Directeur',      '✓','✓','✓','✓','✓','✓','✓'),
        ('Chef Cuisinier', '—','✓','Lecture','—','—','—','—'),
        ('Serveur',        '—','—','✓','—','—','—','—'),
        ('Caissier',       '—','—','Lecture','—','—','—','✓'),
        ('Gest. Stock',    '—','—','—','✓','—','—','—'),
        ('Livreur',        '—','—','—','—','—','✓','—'),
    ]
    data = [header]
    for r in rows_data:
        data.append([Paragraph(str(c), S['small']) for c in r])
    t = Table(data, colWidths=[3.2*cm]+[1.8*cm]*7)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT_BG]),
        ('GRID',       (0,0), (-1,-1), 0.4, BORDER),
        ('ROWPADDING', (0,0), (-1,-1), 5),
        ('ALIGN',      (1,0), (-1,-1), 'CENTER'),
        ('LEFTPADDING',(0,0), (-1,-1), 5),
    ]))
    return t

# ─── Numérotation des pages ──────────────────────────────────────────────────
def add_page_number(canvas, doc):
    canvas.saveState()
    # Pied de page
    canvas.setFillColor(PRIMARY)
    canvas.rect(0, 0, A4[0], 1.2*cm, fill=1, stroke=0)
    canvas.setFillColor(WHITE)
    canvas.setFont('Helvetica', 8)
    canvas.drawCentredString(A4[0]/2, 0.45*cm,
        f'Documentation Système Restaurant ENSPY — Page {doc.page}')
    canvas.restoreState()

# ════════════════════════════════════════════════════════════════════════════
# CONTENU DU DOCUMENT
# ════════════════════════════════════════════════════════════════════════════

def build_story():
    story = []

    # ── PAGE DE COUVERTURE ──────────────────────────────────────────────────
    # Fond bleu simulé par un grand tableau
    cover_data = [[
        Paragraph('🍽', ParagraphStyle('icon', fontSize=52, alignment=TA_CENTER, spaceAfter=8)),
    ], [
        Paragraph('Système de Gestion de Restaurant', S['title']),
    ], [
        Paragraph('ENSPY — Groupe 6', S['subtitle']),
    ], [
        Spacer(1, 0.4*cm),
    ], [
        Paragraph('Documentation Technique Complète', make_style('cov3', fontSize=16,
            textColor=colors.HexColor('#FED7AA'), alignment=TA_CENTER, fontName='Helvetica-Bold')),
    ], [
        Spacer(1, 0.3*cm),
    ], [
        Paragraph(f'Django 4.2 • MySQL 8 • ReportLab • Bootstrap 5', make_style('cov4', fontSize=11,
            textColor=LIGHT_BG, alignment=TA_CENTER)),
    ], [
        Spacer(1, 0.8*cm),
    ], [
        Paragraph(f'Yaoundé, Mai 2026', make_style('cov5', fontSize=10,
            textColor=colors.HexColor('#94A3B8'), alignment=TA_CENTER)),
    ]]
    ct = Table(cover_data, colWidths=[17*cm], rowHeights=None)
    ct.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), PRIMARY),
        ('ROWPADDING', (0,0), (-1,-1), 8),
        ('TOPPADDING',  (0,0), (-1,0), 60),
        ('BOTTOMPADDING', (0,-1), (-1,-1), 60),
        ('ROUNDEDCORNERS', [10]),
    ]))
    story.append(ct)
    story.append(Spacer(1, 1*cm))

    # Résumé rapide
    summary_items = [
        ('Technologie', 'Django 4.2 + Python 3.10+ + MySQL 8'),
        ('Modules',     '7 applications Django (accounts, produits, commandes, stocks, rh, livraisons, dashboard)'),
        ('Rôles',       '8 rôles RBAC (Administrateur, Directeur, Chef Cuisinier, Serveur, Caissier, Stock, Livreur)'),
        ('Date',        datetime.now().strftime('%d/%m/%Y')),
    ]
    story.append(info_table(summary_items))
    story.append(PageBreak())

    # ── TABLE DES MATIÈRES ──────────────────────────────────────────────────
    story.append(section_box('Table des Matières'))
    story.append(Spacer(1, 0.4*cm))
    toc = [
        ('1.', 'Vue d\'ensemble de l\'application'),
        ('2.', 'Architecture technique'),
        ('3.', 'Module Comptes & Authentification (accounts)'),
        ('4.', 'Module Produits, Recettes & Menus (produits)'),
        ('5.', 'Module Commandes, Tables & Factures (commandes)'),
        ('6.', 'Module Gestion des Stocks (stocks)'),
        ('7.', 'Module Ressources Humaines (rh)'),
        ('8.', 'Module Livraisons & Flotte (livraisons)'),
        ('9.', 'Tableau de Bord Analytics (dashboard)'),
        ('10.', 'Flux métier complets'),
        ('11.', 'Installation & Déploiement'),
    ]
    for num, title in toc:
        story.append(Paragraph(f'<b>{num}</b>  {title}', S['toc']))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 1. VUE D'ENSEMBLE
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('1. Vue d\'ensemble de l\'application'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Le Système de Gestion de Restaurant ENSPY est une application web complète développée '
        'avec le framework Django pour la gestion opérationnelle d\'un restaurant. Elle couvre '
        'l\'ensemble des processus métier : prise de commande, gestion de la cuisine, suivi des '
        'stocks, ressources humaines, livraisons et tableau de bord analytique.', S['body']))
    story.append(Spacer(1, 0.2*cm))

    story.append(Paragraph('Fonctionnalités principales', S['h2']))
    feat_data = [
        [Paragraph('<b>Module</b>', S['label']), Paragraph('<b>Description</b>', S['label'])],
        ['🔐 Comptes & RBAC', 'Authentification sécurisée avec 8 rôles distincts et contrôle d\'accès granulaire'],
        ['🍽 Produits', 'Gestion des plats, recettes (avec calcul de coût), menus et ingrédients'],
        ['📋 Commandes', 'Commandes sur place, à emporter ou en livraison avec suivi de statut'],
        ['💳 Factures', 'Génération PDF automatique, gestion des paiements multi-modes'],
        ['📦 Stocks', 'Inventaire temps-réel, alertes critiques, fournisseurs et approvisionnements'],
        ['👥 RH', 'Fiches employés, postes, contrats et historique des affectations'],
        ['🚚 Livraisons', 'Gestion de la flotte de véhicules et suivi des livraisons'],
        ['📊 Dashboard', 'KPIs financiers et 3 graphiques analytiques (Chart.js)'],
    ]
    feat_data_p = [feat_data[0]]
    for row in feat_data[1:]:
        feat_data_p.append([Paragraph(row[0], S['small']), Paragraph(row[1], S['body'])])
    ft = Table(feat_data_p, colWidths=[4*cm, 13*cm])
    ft.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT_BG]),
        ('GRID',       (0,0), (-1,-1), 0.4, BORDER),
        ('ROWPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING',(0,0), (-1,-1), 8),
        ('VALIGN',     (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(ft)
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 2. ARCHITECTURE
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('2. Architecture Technique'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'L\'application suit le patron MVT (Modèle-Vue-Template) de Django. Chaque domaine '
        'métier est encapsulé dans une application Django indépendante, favorisant la '
        'maintenabilité et la séparation des responsabilités.', S['body']))

    story.append(Paragraph('Stack technologique', S['h2']))
    tech_rows = [
        ('Backend', 'Django 4.2 / Python 3.10+'),
        ('Base de données', 'MySQL 8.x (encodage utf8mb4)'),
        ('Frontend', 'Bootstrap 5.3 + Google Material Icons + Police Inter'),
        ('Graphiques', 'Chart.js 4.4 (intégré en JSON via Django context)'),
        ('Génération PDF', 'ReportLab 4.1'),
        ('Formulaires', 'django-crispy-forms + crispy-bootstrap5'),
        ('Authentification', 'AUTH_USER_MODEL personnalisé + RBAC par rôles'),
        ('Filtres', 'django-filter 23.5'),
        ('Images', 'Pillow 10.2'),
    ]
    story.append(info_table(tech_rows))
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph('Structure du projet', S['h2']))
    struct = (
        'restaurant/\n'
        '├── manage.py                  ← Point d\'entrée Django\n'
        '├── requirements.txt           ← Dépendances Python\n'
        '├── .env                       ← Variables d\'environnement (secret)\n'
        '├── restaurant/                ← Configuration principale\n'
        '│   ├── settings.py\n'
        '│   ├── urls.py\n'
        '│   └── wsgi.py / asgi.py\n'
        '├── accounts/                  ← CustomUser + RBAC\n'
        '├── produits/                  ← Plats, Recettes, Menus\n'
        '├── commandes/                 ← Commandes, Factures, Réservations\n'
        '├── stocks/                    ← Stock, Fournisseurs, Approvs\n'
        '├── rh/                        ← Employés, Postes\n'
        '├── livraisons/               ← Livraisons, Véhicules\n'
        '├── dashboard/                 ← Tableau de bord analytique\n'
        '├── templates/                 ← Templates HTML Bootstrap 5\n'
        '└── static/css/restaurant.css  ← Charte graphique'
    )
    story.append(Paragraph(struct.replace('\n', '<br/>'), S['code']))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 3. COMPTES & RBAC
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('3. Module Comptes & Authentification (accounts)'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Ce module étend le modèle utilisateur standard de Django (AbstractUser) pour y '
        'intégrer un système de contrôle d\'accès basé sur les rôles (RBAC). Chaque utilisateur '
        'dispose d\'un rôle unique qui détermine ses droits d\'accès dans toute l\'application.', S['body']))

    story.append(Paragraph('Modèle CustomUser', S['h2']))
    story.append(model_table([
        ['role',          'CharField (choices)',     '8 rôles possibles : administrateur, directeur, chef_cuisinier, cuisinier, serveur, caissier, gestionnaire_stock, livreur'],
        ['telephone',     'CharField',               'Numéro de téléphone de l\'utilisateur'],
        ['photo',         'ImageField',              'Photo de profil (upload dans profils/)'],
        ['date_embauche', 'DateField',               'Date d\'embauche dans le restaurant'],
        ['groups',        'ManyToManyField (Group)', 'Groupes Django (related_name personnalisé)'],
    ]))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Méthodes de contrôle d\'accès', S['h2']))
    story.append(Paragraph(
        'Le modèle expose plusieurs méthodes booléennes permettant de vérifier l\'accès à '
        'chaque section de l\'application sans dupliquer la logique dans les vues :', S['body']))
    methods = [
        ('has_dashboard_access()', 'Admin + Directeur uniquement'),
        ('has_stock_access()',      'Admin, Directeur, Gestionnaire Stock'),
        ('has_rh_access()',         'Admin + Directeur uniquement'),
        ('has_cuisine_access()',    'Admin, Chef Cuisinier, Cuisinier'),
        ('is_livreur()',            'Rôle Livreur uniquement'),
        ('is_caissier()',           'Rôle Caissier uniquement'),
    ]
    story.append(info_table(methods, [5.5*cm, 11.5*cm]))
    story.append(Spacer(1, 0.4*cm))

    story.append(Paragraph('Matrice des droits d\'accès (RBAC)', S['h2']))
    story.append(rbac_table())
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 4. PRODUITS
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('4. Module Produits, Recettes & Menus (produits)'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Ce module gère le catalogue complet du restaurant : ingrédients de base, recettes '
        'de cuisine (avec composition), plats à la carte et menus périodiques.', S['body']))

    story.append(Paragraph('Modèle Categorie', S['h2']))
    story.append(model_table([
        ['nom',         'CharField (unique)',  'Nom de la catégorie (ex : Entrées, Plats, Desserts)'],
        ['description', 'TextField',           'Description optionnelle'],
        ['ordre',       'PositiveSmallInt',    'Ordre d\'affichage dans les menus'],
    ]))

    story.append(Paragraph('Modèle Ingredient', S['h2']))
    story.append(model_table([
        ['nom',            'CharField (unique)',    'Nom de l\'ingrédient'],
        ['unite_mesure',   'CharField',             'Unité : kg, litre, pièce, sachet…'],
        ['seuil_critique', 'DecimalField',          'Quantité minimale déclenchant une alerte stock'],
        ['prix_unitaire',  'DecimalField (FCFA)',   'Prix d\'achat unitaire'],
    ]))

    story.append(Paragraph('Modèle Recette', S['h2']))
    story.append(model_table([
        ['nom',               'CharField',          'Nom de la recette'],
        ['temps_cuisson',     'PositiveIntField',   'Durée de cuisson en minutes'],
        ['instructions',      'TextField',          'Instructions de préparation détaillées'],
        ['niveau_difficulte', 'IntegerChoices',     '1=Facile, 2=Moyen, 3=Difficile, 4=Expert'],
        ['nb_portions',       'PositiveSmallInt',   'Nombre de portions produites'],
        ['ingredients',       'ManyToMany (via CompositionRecette)', 'Ingrédients avec quantités'],
        ['createur',          'ForeignKey (User)',  'Utilisateur ayant créé la recette'],
        ['cout_revient()',     'Méthode calculée',  'Somme : quantité × prix_unitaire de chaque ingrédient'],
    ]))

    story.append(Paragraph('Modèle Plat', S['h2']))
    story.append(model_table([
        ['nom',         'CharField',              'Nom du plat à la carte'],
        ['prix',        'DecimalField (FCFA)',    'Prix de vente'],
        ['disponible',  'BooleanField',           'Plat disponible à la commande (True/False)'],
        ['categorie',   'ForeignKey (Categorie)', 'Catégorie du plat'],
        ['recette',     'OneToOneField (Recette)','Recette associée (optionnel)'],
        ['image',       'ImageField',             'Photo du plat (upload dans plats/)'],
        ['marge_beneficiaire()', 'Méthode', '((prix - coût_revient) / coût_revient) × 100'],
    ]))

    story.append(Paragraph('Modèle Menu', S['h2']))
    story.append(model_table([
        ['nom',         'CharField',             'Intitulé du menu'],
        ['date_debut',  'DateField',             'Début de validité du menu'],
        ['date_fin',    'DateField',             'Fin de validité du menu'],
        ['actif',       'BooleanField',          'Menu actuellement actif'],
        ['plats',       'ManyToManyField (Plat)','Ensemble des plats composant le menu'],
    ]))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 5. COMMANDES
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('5. Module Commandes, Tables & Factures (commandes)'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Cœur opérationnel du restaurant, ce module gère les tables physiques, les réservations '
        'de clients, les commandes (sur place, à emporter ou en livraison), les lignes de '
        'commande et la facturation.', S['body']))

    story.append(Paragraph('Modèle Table', S['h2']))
    story.append(model_table([
        ['numero',       'PositiveSmallInt (unique)', 'Numéro identifiant la table'],
        ['capacite',     'PositiveSmallInt',          'Nombre de couverts maximum'],
        ['est_occupee',  'BooleanField',              'True = table occupée, False = libre'],
        ['localisation', 'CharField',                 'Zone : "Terrasse", "Salle principale", "VIP"…'],
        ['reserver()',   'Méthode',                   'Passe est_occupee à True'],
        ['liberer()',    'Méthode',                   'Passe est_occupee à False'],
    ]))

    story.append(Paragraph('Modèle Reservation', S['h2']))
    story.append(model_table([
        ['nom_client',       'CharField',          'Identité du client'],
        ['telephone_client', 'CharField',          'Contact du client'],
        ['table',            'ForeignKey (Table)', 'Table réservée'],
        ['date_reservation', 'DateTimeField',      'Date et heure de la réservation'],
        ['nb_personnes',     'PositiveSmallInt',   'Nombre de convives'],
        ['statut',           'TextChoices',        'en_attente → confirmee → terminee / annulee'],
        ['serveur',          'ForeignKey (User)',  'Serveur gérant la réservation'],
    ]))

    story.append(Paragraph('Modèle Commande', S['h2']))
    story.append(Paragraph(
        'Le numéro de commande est généré automatiquement au format <b>CMD-YYYYMMDD-XXXX</b> '
        '(UUID tronqué), garantissant l\'unicité.', S['body']))
    story.append(model_table([
        ['numero',           'CharField (auto)',    'Numéro unique généré : CMD-20260508-4521'],
        ['type_commande',    'TextChoices',         'sur_place | livraison | a_emporter'],
        ['statut',           'TextChoices',         'en_attente → en_preparation → pret → servi/livre'],
        ['table',            'ForeignKey (Table)',  'Table concernée (pour commandes sur place)'],
        ['nom_client',       'CharField',           'Nom du client (livraison / emporter)'],
        ['adresse_livraison','TextField',           'Adresse de livraison si applicable'],
        ['serveur',          'ForeignKey (User)',   'Serveur ou caissier en charge'],
        ['montant_total',    'DecimalField (FCFA)', 'Recalculé automatiquement via calculer_total()'],
        ['calculer_total()', 'Méthode',             'Somme des sous-totaux de toutes les lignes'],
        ['est_payee()',      'Méthode',             'True si une facture au statut "paye" existe'],
    ]))

    story.append(Paragraph('Modèle LigneCommande', S['h2']))
    story.append(model_table([
        ['commande',     'ForeignKey (Commande)', 'Commande parente'],
        ['plat',         'ForeignKey (Plat)',     'Plat commandé'],
        ['quantite',     'PositiveSmallInt',       'Nombre d\'unités'],
        ['prix_unitaire','DecimalField (FCFA)',    'Prix copié du plat à la création (historique)'],
        ['sous_total()', 'Méthode',               'quantite × prix_unitaire'],
    ]))

    story.append(Paragraph('Modèle Facture', S['h2']))
    story.append(Paragraph(
        'Le numéro de facture est généré au format <b>FAC-YYYYMMDD-XXXX</b>. '
        'La facture en PDF est produite via ReportLab à la demande.', S['body']))
    story.append(model_table([
        ['commande',        'ForeignKey (Commande)', 'Commande facturée'],
        ['numero_facture',  'CharField (auto)',       'N° unique : FAC-20260508-9812'],
        ['montant',         'DecimalField (FCFA)',    'Montant total de la facture'],
        ['mode_paiement',   'TextChoices',            'especes | carte | mobile_money | virement'],
        ['statut',          'TextChoices',            'en_attente → paye / annule'],
        ['date_emission',   'DateTimeField',          'Horodatage d\'émission'],
        ['date_paiement',   'DateTimeField (null)',   'Horodatage du paiement effectif'],
        ['enregistrer_paiement(mode)', 'Méthode',    'Passe le statut à "paye" et enregistre la date'],
    ]))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 6. STOCKS
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('6. Module Gestion des Stocks (stocks)'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Ce module assure le suivi temps-réel des inventaires, l\'historique complet des '
        'mouvements de stocks (entrées, sorties, ajustements) et la gestion des '
        'approvisionnements auprès des fournisseurs.', S['body']))

    story.append(Paragraph('Modèle Stock', S['h2']))
    story.append(model_table([
        ['ingredient',         'OneToOneField (Ingredient)', 'Ingrédient associé (1-1)'],
        ['quantite_actuelle',  'DecimalField',               'Quantité disponible en stock'],
        ['derniere_mise_a_jour','DateTimeField',             'Horodatage de la dernière modification'],
        ['est_critique()',     'Méthode booléenne',          'True si quantite_actuelle ≤ seuil_critique'],
        ['entrer(quantite)',   'Méthode',                    'Ajoute la quantité et crée une VariationStock ENTREE'],
        ['sortir(quantite)',   'Méthode',                    'Retire la quantité (erreur si insuffisant) et trace la SORTIE'],
    ]))

    story.append(Paragraph('Modèle VariationStock', S['h2']))
    story.append(model_table([
        ['stock',          'ForeignKey (Stock)',   'Stock concerné'],
        ['type_mouvement', 'TextChoices',          'entree | sortie | ajustement'],
        ['quantite',       'DecimalField',         'Volume du mouvement'],
        ['motif',          'CharField',            'Raison du mouvement (ex : "Réception approvisionnement #5")'],
        ['utilisateur',    'ForeignKey (User)',    'Utilisateur ayant effectué le mouvement'],
        ['date_mouvement', 'DateTimeField',        'Horodatage automatique du mouvement'],
    ]))

    story.append(Paragraph('Modèle Fournisseur', S['h2']))
    story.append(model_table([
        ['nom',       'CharField',    'Raison sociale du fournisseur'],
        ['contact',   'CharField',    'Personne de contact'],
        ['telephone', 'CharField',    'Numéro de téléphone'],
        ['email',     'EmailField',   'Adresse e-mail'],
        ['adresse',   'TextField',    'Adresse postale'],
        ['actif',     'BooleanField', 'Fournisseur actif ou archivé'],
    ]))

    story.append(Paragraph('Modèle Approvisionnement', S['h2']))
    story.append(model_table([
        ['fournisseur',    'ForeignKey (Fournisseur)', 'Fournisseur choisi'],
        ['ingredient',     'ForeignKey (Ingredient)',  'Ingrédient commandé'],
        ['quantite',       'DecimalField',             'Quantité commandée'],
        ['prix_total',     'DecimalField (FCFA)',      'Coût total de la commande'],
        ['statut',         'TextChoices',              'en_commande → recu / annule'],
        ['gestionnaire',   'ForeignKey (User)',        'Gestionnaire de stock responsable'],
        ['receptionner()', 'Méthode (transaction)',    'Passe le statut à recu et appelle stock.entrer()'],
    ]))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 7. RH
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('7. Module Ressources Humaines (rh)'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Le module RH centralise les informations administratives du personnel : fiches '
        'employés, postes budgétés, types de contrats et historique des affectations.', S['body']))

    story.append(Paragraph('Modèle Poste', S['h2']))
    story.append(model_table([
        ['titre',       'CharField (unique)', 'Intitulé du poste (ex : Chef Cuisinier)'],
        ['description', 'TextField',          'Description des missions'],
        ['salaire_base','DecimalField (FCFA)','Salaire de référence du poste'],
        ['actif',       'BooleanField',       'Poste à pourvoir ou archivé'],
    ]))

    story.append(Paragraph('Modèle Employe', S['h2']))
    story.append(model_table([
        ['utilisateur',  'OneToOneField (User)', 'Compte de connexion associé'],
        ['poste',        'ForeignKey (Poste)',   'Poste actuel occupé'],
        ['sexe',         'TextChoices',          'H = Homme, F = Femme'],
        ['date_embauche','DateField',            'Date d\'entrée dans l\'établissement'],
        ['type_contrat', 'TextChoices',          'cdi | cdd | stage | freelance'],
        ['salaire',      'DecimalField (FCFA)',  'Salaire mensuel réel'],
        ['numero_cni',   'CharField',            'Numéro CNI (Carte Nationale d\'Identité)'],
        ['superviseur',  'ForeignKey (self)',    'Lien hiérarchique vers le superviseur direct'],
        ['anciennete_annees()', 'Méthode',       'Calcule le nombre d\'années depuis date_embauche'],
    ]))

    story.append(Paragraph('Modèle Affectation', S['h2']))
    story.append(model_table([
        ['employe',    'ForeignKey (Employe)', 'Employé concerné'],
        ['poste',      'ForeignKey (Poste)',   'Poste affecté'],
        ['date_debut', 'DateField',            'Début de l\'affectation'],
        ['date_fin',   'DateField (null)',     'Fin de l\'affectation (null = en cours)'],
        ['notes',      'TextField',            'Informations complémentaires'],
    ]))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 8. LIVRAISONS
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('8. Module Livraisons & Flotte (livraisons)'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Ce module orchestre les livraisons à domicile en liant les commandes aux '
        'déplacements de la flotte de véhicules.', S['body']))

    story.append(Paragraph('Modèle Vehicule', S['h2']))
    story.append(model_table([
        ['immatriculation', 'CharField (unique)',  'Plaque d\'immatriculation'],
        ['type_vehicule',   'TextChoices',         'moto | voiture | camionnette | velo'],
        ['disponible',      'BooleanField',        'Véhicule disponible pour une mission'],
        ['notes',           'TextField',           'Informations de maintenance ou état'],
    ]))

    story.append(Paragraph('Modèle Deplacement', S['h2']))
    story.append(model_table([
        ['chauffeur',    'ForeignKey (User)',     'Livreur assigné'],
        ['vehicule',     'ForeignKey (Vehicule)', 'Véhicule utilisé'],
        ['destination',  'CharField',             'Adresse de destination'],
        ['date_depart',  'DateTimeField',         'Heure de départ'],
        ['date_arrivee', 'DateTimeField (null)',  'Heure d\'arrivée enregistrée'],
        ['statut',       'TextChoices',           'planifie → en_cours → termine / annule'],
        ['distance_km',  'DecimalField (null)',   'Distance parcourue en km'],
    ]))

    story.append(Paragraph('Modèle Livraison', S['h2']))
    story.append(model_table([
        ['commande',               'OneToOneField (Commande)',  'Commande en livraison (1 livraison par commande)'],
        ['deplacement',            'ForeignKey (Deplacement)',  'Déplacement associé (chauffeur + véhicule)'],
        ['statut',                 'TextChoices',              'en_attente → en_route → livree / echouee'],
        ['adresse',                'TextField',                'Adresse de livraison du client'],
        ['instructions',           'TextField',                'Instructions spéciales (code d\'entrée, étage…)'],
        ['date_livraison_prevue',  'DateTimeField (null)',     'Heure estimée d\'arrivée'],
        ['date_livraison_effective','DateTimeField (null)',    'Heure réelle de livraison'],
    ]))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 9. DASHBOARD
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('9. Tableau de Bord Analytics (dashboard)'))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Le tableau de bord est accessible à l\'administrateur et au directeur. Il calcule '
        'des indicateurs clés de performance (KPIs) en temps réel et alimente trois '
        'graphiques Chart.js sérialisés en JSON dans le contexte Django.', S['body']))

    story.append(Paragraph('Indicateurs KPI calculés', S['h2']))
    kpi_rows = [
        [Paragraph('<b>Indicateur</b>', S['label']), Paragraph('<b>Calcul</b>', S['label']), Paragraph('<b>Usage</b>', S['label'])],
        ['CA du mois', 'SUM(Facture.montant WHERE statut=paye AND mois courant)', 'Chiffre d\'affaires mensuel'],
        ['Nb commandes mois', 'COUNT(Commande WHERE date ≥ début du mois)', 'Volume d\'activité'],
        ['Commandes en attente', 'COUNT(Commande WHERE statut=en_attente)', 'File de préparation'],
        ['Commandes en préparation', 'COUNT(Commande WHERE statut=en_preparation)', 'Charge cuisine'],
        ['Stocks critiques', 'Filtre : Stock.quantite_actuelle ≤ seuil_critique', 'Alertes d\'approvisionnement'],
    ]
    kpi_data_p = [kpi_rows[0]]
    for row in kpi_rows[1:]:
        kpi_data_p.append([Paragraph(c, S['small']) for c in row])
    kt = Table(kpi_data_p, colWidths=[4.5*cm, 8*cm, 4.5*cm])
    kt.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT_BG]),
        ('GRID', (0,0), (-1,-1), 0.4, BORDER),
        ('ROWPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING',(0,0), (-1,-1), 6),
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
    ]))
    story.append(kt)
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Graphiques Chart.js', S['h2']))
    charts = [
        ('CA journalier (30 jours)', 'Graphique en courbe — Factures.montant groupées par jour (TruncDate) sur les 30 derniers jours'),
        ('Répartition par statut',   'Graphique circulaire — COUNT(Commande) groupé par statut (en_attente, en_preparation, pret, servi…)'),
        ('Top 5 plats',              'Graphique en barres — SUM(LigneCommande.quantite) groupé par plat__nom, limité aux 5 premiers'),
    ]
    story.append(info_table(charts, [5.5*cm, 11.5*cm]))
    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph(
        'Les données JSON sont injectées dans le template via le contexte Django et '
        'consommées directement par Chart.js côté client, sans appel API supplémentaire.', S['body']))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 10. FLUX MÉTIER
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('10. Flux Métier Complets'))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Flux 1 — Commande sur place', S['h2']))
    flux1 = [
        '1. Le serveur se connecte avec son rôle "serveur".',
        '2. Il crée une nouvelle Commande (type = sur_place) et sélectionne une Table libre.',
        '3. Il ajoute des LigneCommande (plat + quantité) ; le prix_unitaire est copié du plat.',
        '4. La Commande passe au statut "en_attente".',
        '5. La cuisine reçoit la commande et la passe à "en_preparation".',
        '6. Quand les plats sont prêts, le statut passe à "pret".',
        '7. Le serveur sert et change le statut en "servi".',
        '8. Le caissier émet une Facture et enregistre le paiement (mode + date).',
        '9. La table est libérée (table.liberer()).',
    ]
    for step in flux1:
        story.append(Paragraph(step, S['body']))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph('Flux 2 — Commande en livraison', S['h2']))
    flux2 = [
        '1. Le serveur crée une Commande (type = livraison) avec nom_client et adresse_livraison.',
        '2. Une Livraison est créée et liée à la Commande (relation OneToOne).',
        '3. Un Deplacement est créé avec chauffeur (livreur) + vehicule (disponible).',
        '4. La Livraison passe à "en_route", le véhicule est marqué indisponible.',
        '5. À la livraison physique, le statut Livraison → "livree", Commande → "livre".',
        '6. Le véhicule redevient disponible.',
    ]
    for step in flux2:
        story.append(Paragraph(step, S['body']))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph('Flux 3 — Approvisionnement stock', S['h2']))
    flux3 = [
        '1. Le gestionnaire de stock constate une alerte critique (quantite ≤ seuil_critique).',
        '2. Il crée un Approvisionnement (fournisseur + ingrédient + quantité + prix_total).',
        '3. Le statut initial est "en_commande".',
        '4. À réception physique, il clique "Réceptionner" → appel de receptionner().',
        '5. La méthode (transaction atomique) passe le statut à "recu" et appelle stock.entrer().',
        '6. Une VariationStock (type=entree) est créée pour traçabilité complète.',
    ]
    for step in flux3:
        story.append(Paragraph(step, S['body']))

    story.append(Spacer(1, 0.2*cm))
    story.append(Paragraph('Flux 4 — Création d\'un plat avec recette', S['h2']))
    flux4 = [
        '1. Le chef cuisinier crée une Recette avec ses instructions et son niveau de difficulté.',
        '2. Il ajoute des CompositionRecette (ingrédient + quantité nécessaire) via le formset.',
        '3. Le coût de revient est calculé dynamiquement : Σ(quantité × prix_unitaire).',
        '4. Il crée un Plat lié à cette Recette et fixe le prix de vente.',
        '5. La marge bénéficiaire est calculée : ((prix - coût) / coût) × 100.',
        '6. Le plat est rendu disponible (disponible=True) et appara dans les commandes.',
    ]
    for step in flux4:
        story.append(Paragraph(step, S['body']))
    story.append(PageBreak())

    # ────────────────────────────────────────────────────────────────────────
    # 11. INSTALLATION
    # ────────────────────────────────────────────────────────────────────────
    story.append(section_box('11. Installation & Déploiement'))
    story.append(Spacer(1, 0.3*cm))

    story.append(Paragraph('Prérequis', S['h2']))
    story.append(info_table([
        ('Python', '>= 3.10'),
        ('MySQL',  '>= 8.0 (encodage utf8mb4)'),
        ('pip',    'Inclus avec Python'),
    ]))

    story.append(Paragraph('Étapes d\'installation', S['h2']))
    install_steps = [
        ('1. Cloner le projet', 'git clone <url_projet> && cd restaurant/'),
        ('2. Environnement virtuel', 'python -m venv venv && source venv/bin/activate'),
        ('3. Dépendances', 'pip install -r requirements.txt'),
        ('4. Base de données', 'Créer la base MySQL : restaurant_enspy (voir README)'),
        ('5. Variables d\'env', 'cp .env.example .env  →  renseigner DB_*, SECRET_KEY'),
        ('6. Migrations', 'python manage.py makemigrations && python manage.py migrate'),
        ('7. Données initiales', 'python manage.py seed_data'),
        ('8. Lancer le serveur', 'python manage.py runserver  →  http://localhost:8000'),
    ]
    story.append(info_table(install_steps, [4.5*cm, 12.5*cm]))

    story.append(Spacer(1, 0.3*cm))
    story.append(Paragraph('Comptes créés par seed_data', S['h2']))
    accounts_rows = [
        [Paragraph(h, S['label']) for h in ['Identifiant', 'Mot de passe', 'Rôle']],
        ['admin',     'Admin@2026!', 'Administrateur'],
        ['directeur', 'Demo@2026!',  'Directeur'],
        ['chef',      'Demo@2026!',  'Chef Cuisinier'],
        ['serveur1',  'Demo@2026!',  'Serveur'],
        ['caissier1', 'Demo@2026!',  'Caissier'],
        ['stock1',    'Demo@2026!',  'Gestionnaire Stock'],
    ]
    acc_p = [accounts_rows[0]]
    for row in accounts_rows[1:]:
        acc_p.append([Paragraph(c, S['small']) for c in row])
    at = Table(acc_p, colWidths=[5*cm, 5*cm, 7*cm])
    at.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY),
        ('TEXTCOLOR',  (0,0), (-1,0), WHITE),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [WHITE, LIGHT_BG]),
        ('GRID', (0,0), (-1,-1), 0.4, BORDER),
        ('ROWPADDING', (0,0), (-1,-1), 6),
        ('LEFTPADDING',(0,0), (-1,-1), 8),
    ]))
    story.append(at)

    story.append(Spacer(1, 0.5*cm))
    story.append(HR(PRIMARY, 2))
    story.append(Paragraph(
        '<i>ENSPY Groupe 6 — Yaoundé 2026 — Documentation générée automatiquement avec ReportLab</i>',
        S['caption']))

    return story


# ─── MAIN ────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    doc = SimpleDocTemplate(
        OUTPUT,
        pagesize=A4,
        leftMargin=2*cm, rightMargin=2*cm,
        topMargin=2*cm,  bottomMargin=2*cm,
        title='Documentation Restaurant ENSPY',
        author='ENSPY Groupe 6',
        subject='Système de gestion de restaurant Django',
    )
    story = build_story()
    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)
    print(f'✅ PDF généré : {OUTPUT}')

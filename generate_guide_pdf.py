#!/usr/bin/env python3
"""Generate PDF user guide for Restaurant ENSPY using ReportLab."""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, PageBreak)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY

OUTPUT = "/home/megane/ksm/restaurant/guide_utilisation_enspy.pdf"

doc = SimpleDocTemplate(
    OUTPUT, pagesize=A4,
    leftMargin=2*cm, rightMargin=2*cm,
    topMargin=2*cm, bottomMargin=2*cm,
    title="Guide d'Utilisation — Restaurant ENSPY",
    author="ENSPY Groupe 6"
)

styles = getSampleStyleSheet()

ORANGE = colors.HexColor("#E65100")
BLUE   = colors.HexColor("#1565C0")
LIGHT  = colors.HexColor("#FFF3E0")
GRAY   = colors.HexColor("#F5F5F5")
DGRAY  = colors.HexColor("#616161")
GREEN  = colors.HexColor("#2E7D32")

h1_s = ParagraphStyle("h1", parent=styles["Heading1"], fontSize=20, textColor=ORANGE,
                       spaceAfter=6, spaceBefore=14)
h2_s = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=13, textColor=BLUE,
                       spaceAfter=4, spaceBefore=10)
h3_s = ParagraphStyle("h3", parent=styles["Heading3"], fontSize=11, textColor=DGRAY,
                       spaceAfter=2, spaceBefore=6)
body_s = ParagraphStyle("body", parent=styles["Normal"], fontSize=9.5,
                         spaceAfter=4, leading=14, alignment=TA_JUSTIFY)
bullet_s = ParagraphStyle("bullet", parent=styles["Normal"], fontSize=9.5,
                            spaceAfter=3, leading=13, leftIndent=14)
note_s = ParagraphStyle("note", parent=styles["Normal"], fontSize=9,
                          backColor=LIGHT, leftIndent=8, rightIndent=8,
                          spaceAfter=6, spaceBefore=2, leading=12,
                          borderColor=ORANGE, borderWidth=0.5, borderPad=4)
center_s = ParagraphStyle("center", parent=styles["Normal"], fontSize=9,
                            alignment=TA_CENTER, textColor=DGRAY)
th_s = ParagraphStyle("th", parent=styles["Normal"], fontSize=9, textColor=colors.white)
td_s = ParagraphStyle("td", parent=styles["Normal"], fontSize=9, leading=12)

story = []


def HR():
    story.append(HRFlowable(width="100%", thickness=0.5,
                              color=colors.HexColor("#BDBDBD"), spaceAfter=6))

def H(text, level=1):
    if level == 1:
        story.append(Paragraph(text, h1_s))
        story.append(HRFlowable(width="100%", thickness=1.5, color=ORANGE, spaceAfter=8))
    elif level == 2:
        story.append(Paragraph(text, h2_s))
    else:
        story.append(Paragraph(text, h3_s))

def P(text):
    story.append(Paragraph(text, body_s))

def B(items):
    for item in items:
        story.append(Paragraph("&#8226; " + item, bullet_s))

def NOTE(text):
    story.append(Paragraph("<b>&#9888;</b> " + text, note_s))

def SP(n=1):
    story.append(Spacer(1, n * 0.3 * cm))

def TBLE(headers, rows, col_widths=None):
    th_row = [Paragraph("<b>" + h + "</b>", th_s) for h in headers]
    data = [th_row]
    for row in rows:
        data.append([Paragraph(str(c), td_s) for c in row])
    if col_widths is None:
        w = 17 * cm / len(headers)
        col_widths = [w] * len(headers)
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  BLUE),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  colors.white),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [colors.white, GRAY]),
        ("GRID",          (0, 0), (-1, -1), 0.4, colors.HexColor("#BDBDBD")),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING",   (0, 0), (-1, -1), 6),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(t)
    story.append(Spacer(1, 0.4 * cm))


# ─── PAGE DE COUVERTURE ─────────────────────────────────────────────────────
story.append(Spacer(1, 3 * cm))
story.append(Paragraph("Restaurant ENSPY", ParagraphStyle(
    "cov1", parent=styles["Normal"], fontSize=32, textColor=ORANGE, alignment=TA_CENTER)))
story.append(Spacer(1, 0.4 * cm))
story.append(Paragraph("Guide d'Utilisation", ParagraphStyle(
    "cov2", parent=styles["Normal"], fontSize=20, textColor=BLUE, alignment=TA_CENTER)))
story.append(Spacer(1, 0.5 * cm))
story.append(HRFlowable(width="60%", thickness=2, color=ORANGE, hAlign="CENTER"))
story.append(Spacer(1, 0.5 * cm))
story.append(Paragraph("Systeme de Gestion Restaurant — Django 4.2", ParagraphStyle(
    "cov3", parent=styles["Normal"], fontSize=11, textColor=DGRAY, alignment=TA_CENTER)))
story.append(Spacer(1, 0.3 * cm))
story.append(Paragraph("URL : http://localhost:8000", ParagraphStyle(
    "cov4", parent=styles["Normal"], fontSize=10, textColor=BLUE, alignment=TA_CENTER)))
story.append(Spacer(1, 6 * cm))
story.append(Paragraph("ENSPY Groupe 6 — Yaounde, Juin 2026", center_s))
story.append(PageBreak())

# ─── 1. CONNEXION ────────────────────────────────────────────────────────────
H("1. Connexion et Comptes")
H("1.1 Se connecter", 2)
B([
    "Ouvrez votre navigateur et allez sur <b>http://localhost:8000</b>",
    "Saisissez votre <b>nom d'utilisateur</b> et votre <b>mot de passe</b>",
    "Cliquez sur <b>Se connecter</b>",
])
SP()
H("1.2 Comptes de demonstration", 2)
TBLE(
    ["Role", "Nom d'utilisateur", "Mot de passe"],
    [
        ["Administrateur",     "admin",      "Admin@2026!"],
        ["Directeur",          "directeur",  "Demo@2026!"],
        ["Chef Cuisinier",     "chef",       "Demo@2026!"],
        ["Serveur",            "serveur1",   "Demo@2026!"],
        ["Caissier",           "caissier1",  "Demo@2026!"],
        ["Gestionnaire Stock", "stock1",     "Demo@2026!"],
    ],
    col_widths=[5.5*cm, 5.5*cm, 6*cm]
)
H("1.3 Changer son mot de passe", 2)
B([
    "Cliquez sur votre avatar en haut a droite",
    "Selectionnez <b>Changer le mot de passe</b>",
    "Saisissez l'ancien puis le nouveau mot de passe (2 fois)",
    "Cliquez sur <b>Enregistrer</b>",
])
HR()

# ─── 2. TABLEAU DE BORD ──────────────────────────────────────────────────────
H("2. Tableau de Bord")
P("Le tableau de bord est la <b>page d'accueil</b> apres connexion.")
H("2.1 Indicateurs (KPIs)", 2)
TBLE(
    ["Indicateur", "Description"],
    [
        ["Chiffre d'affaires du jour", "Total des factures payees aujourd'hui"],
        ["Commandes actives",          "Commandes en attente ou en preparation"],
        ["Alertes stock",              "Ingredients sous le seuil critique"],
        ["Reservations",               "Reservations confirmees du jour"],
    ],
    col_widths=[7*cm, 10*cm]
)
H("2.2 Graphiques", 2)
B([
    "<b>Chiffre d'affaires par jour</b> (7 derniers jours) — graphique en barres",
    "<b>Commandes par statut</b> — graphique en donut",
    "<b>Top 5 plats commandes</b> — graphique en barres horizontales",
])
HR()

# ─── 3. COMMANDES ────────────────────────────────────────────────────────────
story.append(PageBreak())
H("3. Module Commandes")
NOTE("Module corrige : un seul bouton de creation, erreurs visibles si aucun plat selectionne.")
SP()

H("3.1 Creer une commande", 2)
B([
    "Dans la liste des commandes, cliquez sur <b>+ Nouvelle commande</b>",
    "Remplissez la section <b>Informations de la commande</b> :",
])
story.append(Paragraph("&#160;&#160;&#160;&#160;&#8226; Type : Sur place / Livraison / A emporter", bullet_s))
story.append(Paragraph("&#160;&#160;&#160;&#160;&#8226; Table : selectionnez une table libre (si sur place)", bullet_s))
story.append(Paragraph("&#160;&#160;&#160;&#160;&#8226; Nom du client : optionnel", bullet_s))
B([
    "Dans la section <b>Plats commandes</b> : selectionnez un plat par ligne, saisissez la quantite",
    "Pour ajouter des plats : cliquez sur <b>+ Ajouter un plat</b>",
    "Pour supprimer une ligne : cochez la case dans la colonne Suppr.",
    "Cliquez sur <b>Creer la commande</b> (bouton unique en bas de page)",
])
NOTE("Au moins 1 plat doit etre selectionne. Un message rouge s'affiche si une ligne est vide.")
SP()

H("3.2 Changer le statut d'une commande", 2)
TBLE(
    ["Statut", "Description"],
    [
        ["En attente",      "Commande recue, pas encore traitee"],
        ["En preparation",  "La cuisine prepare les plats"],
        ["Pret",            "Plats prets a servir"],
        ["Servi",           "Commande remise au client"],
        ["Livre",           "Pour les commandes a domicile"],
        ["Annule",          "Commande annulee"],
    ],
    col_widths=[5.5*cm, 11.5*cm]
)

H("3.3 Enregistrer un paiement / Facture", 2)
B([
    "Ouvrez le detail de la commande",
    "Cliquez sur <b>Enregistrer paiement</b> (bouton vert)",
    "Choisissez le mode de paiement : Especes / Carte / Mobile Money / Virement",
    "Cliquez sur <b>Valider le paiement</b>",
    "La facture est generee automatiquement et la table est liberee",
])
SP()

H("3.4 Telecharger une facture en PDF", 2)
B([
    "Menu -> Commandes -> Factures",
    "Cliquez sur la facture concernee",
    "Cliquez sur <b>Telecharger PDF</b>",
])
SP()

H("3.5 Gerer les reservations", 2)
B([
    "Menu -> Commandes -> Reservations -> <b>+ Nouvelle reservation</b>",
    "Renseignez : nom client, telephone, table, date/heure, nombre de personnes",
    "Cliquez sur <b>Reserver</b>",
])
HR()

# ─── 4. PRODUITS ─────────────────────────────────────────────────────────────
story.append(PageBreak())
H("4. Module Produits")
P("<b>Acces :</b> Menu -> Produits — <b>Roles :</b> Admin, Directeur, Chef Cuisinier")
SP()

H("4.1 Gerer les plats", 2)
B([
    "Menu -> Produits -> Plats -> <b>+ Nouveau plat</b>",
    "Renseignez : nom, categorie, prix (FCFA), description",
    "Cochez <b>Disponible</b> pour que le plat apparaisse dans les commandes",
])
SP()

H("4.2 Creer une recette", 2)
B([
    "Menu -> Produits -> Recettes -> <b>+ Nouvelle recette</b>",
    "Associez la recette a un plat",
    "Ajoutez les lignes d'ingredients (ingredient + quantite + unite)",
])
SP()

H("4.3 Gerer les menus", 2)
B([
    "Menu -> Produits -> Menus -> <b>+ Nouveau menu</b>",
    "Associez des plats au menu et definissez un prix global",
])
SP()

H("4.4 Gerer les ingredients", 2)
B([
    "Menu -> Produits -> Ingredients",
    "Creez les ingredients de base avec leur unite de mesure (kg, litre, unite...)",
])
HR()

# ─── 5. STOCKS ───────────────────────────────────────────────────────────────
H("5. Module Stocks")
P("<b>Acces :</b> Menu -> Stocks — <b>Roles :</b> Admin, Directeur, Gestionnaire Stock")
SP()

H("5.1 Voir l'inventaire", 2)
B([
    "Tableau avec tous les ingredients et leur quantite en stock",
    "Alerte rouge = stock critique (sous le seuil d'alerte)",
])

H("5.2 Enregistrer un mouvement de stock", 2)
B([
    "Menu -> Stocks -> Mouvements -> <b>+ Nouveau mouvement</b>",
    "Type : Entree (reapprovisionnement) ou Sortie (consommation)",
    "Selectionnez l'ingredient, la quantite, la raison",
])

H("5.3 Creer un approvisionnement", 2)
B([
    "Menu -> Stocks -> Approvisionnements -> <b>+ Nouvel approvisionnement</b>",
    "Selectionnez le fournisseur, la date, les lignes de commande",
    "Le stock est mis a jour automatiquement apres sauvegarde",
])
HR()

# ─── 6. LIVRAISONS ───────────────────────────────────────────────────────────
H("6. Module Livraisons")
P("<b>Acces :</b> Menu -> Livraisons — <b>Roles :</b> Admin, Directeur, Livreur")
SP()

H("6.1 Creer une livraison", 2)
B([
    "Menu -> Livraisons -> <b>+ Nouvelle livraison</b>",
    "Associez la livraison a une commande de type Livraison",
    "Assignez un livreur et un vehicule, definissez l'adresse de livraison",
])

H("6.2 Gerer les vehicules", 2)
B([
    "Menu -> Livraisons -> Vehicules",
    "Ajoutez les vehicules (moto, voiture) avec plaque d'immatriculation",
])
HR()

# ─── 7. RH ───────────────────────────────────────────────────────────────────
story.append(PageBreak())
H("7. Module Ressources Humaines")
P("<b>Acces :</b> Menu -> RH — <b>Roles :</b> Admin, Directeur")
SP()

H("7.1 Gerer les employes", 2)
B([
    "Menu -> RH -> Employes -> <b>+ Nouvel employe</b>",
    "Renseignez : nom, prenom, poste, date d'embauche, contact",
])

H("7.2 Gerer les postes", 2)
B([
    "Menu -> RH -> Postes",
    "Creez les postes de travail (Serveur, Cuisinier, Livreur...)",
])
HR()

# ─── 8. UTILISATEURS ─────────────────────────────────────────────────────────
H("8. Gestion des Utilisateurs")
P("<b>Acces :</b> Menu -> Utilisateurs — Admin / Directeur uniquement")
SP()

H("8.1 Creer un utilisateur", 2)
B([
    "Menu -> Utilisateurs -> <b>+ Nouvel utilisateur</b>",
    "Renseignez : nom d'utilisateur, prenom, nom, email, mot de passe",
    "Attribuez un <b>role</b> (voir section 9)",
])

H("8.2 Desactiver un compte", 2)
B([
    "Dans la fiche utilisateur, decochez <b>Actif</b> et sauvegardez",
    "L'utilisateur ne pourra plus se connecter",
])
HR()

# ─── 9. ROLES ────────────────────────────────────────────────────────────────
H("9. Roles et Permissions")
TBLE(
    ["Role", "Commandes", "Produits", "Stocks", "RH", "Livraisons", "Utilisateurs"],
    [
        ["Administrateur",      "Complet", "Complet", "Complet", "Complet", "Complet", "Complet"],
        ["Directeur",           "Complet", "Complet", "Complet", "Complet", "Complet", "Lecture"],
        ["Chef Cuisinier",      "Lecture", "Complet", "Lecture", "—", "—", "—"],
        ["Serveur",             "Complet", "Lecture", "—", "—", "—", "—"],
        ["Caissier",            "Complet", "Lecture", "—", "—", "—", "—"],
        ["Gestionnaire Stock",  "—", "Lecture", "Complet", "—", "—", "—"],
        ["Livreur",             "—", "—", "—", "—", "Complet", "—"],
    ],
    col_widths=[3.8*cm, 2.3*cm, 2.2*cm, 2.1*cm, 1.8*cm, 2.3*cm, 2.5*cm]
)
HR()

# ─── 10. FAQ ─────────────────────────────────────────────────────────────────
H("10. FAQ et Depannage")

faq_items = [
    (
        "Je cree une commande mais elle reste vide (aucun plat)",
        "Vous n'avez pas selectionne de plat dans les lignes. Chaque ligne doit avoir un plat "
        "choisi dans la liste deroulante. Un message rouge vous avertit si une ligne est vide."
    ),
    (
        "Les tables ne s'affichent pas dans le formulaire de commande",
        "Toutes les tables sont occupees. Liberez une table en mettant sa commande au statut "
        "Servi (la table est liberee automatiquement)."
    ),
    (
        "Un plat n'apparait pas dans la liste lors d'une commande",
        "Le plat n'est pas marque Disponible. Allez dans Produits -> Plats, editez le plat "
        "et cochez Disponible."
    ),
    (
        "Je ne peux pas acceder a un module",
        "Votre role ne vous donne pas acces a ce module. Contactez un administrateur pour "
        "modifier votre role."
    ),
    (
        "Acces a l'interface d'administration Django",
        "URL : http://localhost:8000/admin/ — Compte : admin / Admin@2026!"
    ),
]
for q, a in faq_items:
    story.append(Paragraph("<b>? " + q + "</b>", ParagraphStyle(
        "faq_q", parent=styles["Normal"], fontSize=10, textColor=BLUE,
        spaceAfter=2, spaceBefore=8)))
    story.append(Paragraph(a, body_s))

HR()

# ─── WORKFLOW ─────────────────────────────────────────────────────────────────
H("Flux de travail typique — Service du midi")
TBLE(
    ["Etape", "Action"],
    [
        ["1. Client arrive",    "Le serveur cree une Commande (type: Sur place, Table: 3)"],
        ["",                    "-> Ajoute les plats choisis -> Clic Creer la commande"],
        ["2. Chef recoit",      "Passe le statut a En preparation"],
        ["3. Plats prets",      "Le chef passe le statut a Pret"],
        ["4. Service",          "Serveur apporte les plats -> Passe le statut a Servi"],
        ["5. Paiement",         "Caissier clique Enregistrer paiement -> choisit le mode -> Valide"],
        ["Resultat",            "Facture PDF generee, table liberee automatiquement"],
    ],
    col_widths=[4.5*cm, 12.5*cm]
)

# ─── PIED DE PAGE ─────────────────────────────────────────────────────────────
story.append(Spacer(1, 1 * cm))
story.append(HRFlowable(width="100%", thickness=0.5, color=DGRAY))
story.append(Spacer(1, 0.2 * cm))
story.append(Paragraph(
    "Restaurant ENSPY — ENSPY Groupe 6 — Yaounde 2026",
    center_s
))

doc.build(story)
print("PDF genere avec succes :", OUTPUT)

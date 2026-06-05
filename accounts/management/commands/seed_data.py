"""
Management command: seed_data
Initialise les données de base avec un compte de test pour chaque rôle.
Usage : python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()


class Command(BaseCommand):
    help = 'Crée les données initiales + comptes de test pour chaque rôle'

    def handle(self, *args, **options):
        with transaction.atomic():
            self._create_superadmin()
            self._create_categories()
            self._create_tables()
            self._create_postes()
            self._create_demo_users()
            self._create_demo_taches()
        self.stdout.write(self.style.SUCCESS('\n🎉 Initialisation terminée ! Lancez : python manage.py runserver'))

    # ── Superadmin ─────────────────────────────────────────────────────────
    def _create_superadmin(self):
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser(
                username='admin',
                email='admin@enspy.cm',
                password='Admin@2026!',
                first_name='Super',
                last_name='Admin',
                role='administrateur',
            )
            self.stdout.write(self.style.SUCCESS('✓ Superadmin créé  (admin / Admin@2026!)'))
        else:
            self.stdout.write('  Superadmin déjà présent.')

    # ── Catégories produits ────────────────────────────────────────────────
    def _create_categories(self):
        from produits.models import Categorie
        cats = [
            ('Entrées', 1), ('Plats principaux', 2), ('Grillades', 3),
            ('Poissons', 4), ('Végétarien', 5), ('Desserts', 6),
            ('Boissons', 7), ('Snacks', 8),
        ]
        for nom, ordre in cats:
            Categorie.objects.get_or_create(nom=nom, defaults={'ordre': ordre})
        self.stdout.write(self.style.SUCCESS(f'✓ {len(cats)} catégories prêtes.'))

    # ── Tables du restaurant ────────────────────────────────────────────────
    def _create_tables(self):
        from commandes.models import Table
        if Table.objects.exists():
            self.stdout.write('  Tables déjà présentes.')
            return
        tables = [
            (1, 4, 'Salle principale'), (2, 4, 'Salle principale'),
            (3, 6, 'Salle principale'), (4, 6, 'Salle principale'),
            (5, 2, 'Terrasse'), (6, 2, 'Terrasse'),
            (7, 8, 'Salle VIP'), (8, 10, 'Grande salle'),
        ]
        for numero, capacite, loc in tables:
            Table.objects.create(numero=numero, capacite=capacite, localisation=loc)
        self.stdout.write(self.style.SUCCESS(f'✓ {len(tables)} tables créées.'))

    # ── Postes RH ──────────────────────────────────────────────────────────
    def _create_postes(self):
        from rh.models import Poste
        postes = [
            ('Directeur', 800000), ('Chef Cuisinier', 500000),
            ('Cuisinier', 350000), ('Serveur', 250000),
            ('Caissier', 280000), ('Gestionnaire Stock', 300000),
            ('Livreur', 220000), ("Agent d'entretien", 200000),
        ]
        for titre, salaire in postes:
            Poste.objects.get_or_create(titre=titre, defaults={'salaire_base': salaire})
        self.stdout.write(self.style.SUCCESS(f'✓ {len(postes)} postes créés.'))

    # ── Comptes de test par rôle ───────────────────────────────────────────
    def _create_demo_users(self):
        """Crée un compte de test pour chaque rôle."""
        demo_users = [
            dict(username='directeur', first_name='Jean', last_name='Kamga',
                 email='directeur@enspy.cm', password='Demo@2026!', role='directeur'),
            dict(username='chef', first_name='Marie', last_name='Biya',
                 email='chef@enspy.cm', password='Demo@2026!', role='chef_cuisinier'),
            dict(username='cuisinier1', first_name='Olivier', last_name='Fon',
                 email='cuisinier1@enspy.cm', password='Demo@2026!', role='cuisinier'),
            dict(username='cuisinier2', first_name='Samuel', last_name='Ateba',
                 email='cuisinier2@enspy.cm', password='Demo@2026!', role='cuisinier'),
            dict(username='serveur1', first_name='Paul', last_name='Mbarga',
                 email='serveur1@enspy.cm', password='Demo@2026!', role='serveur'),
            dict(username='serveur2', first_name='Lucie', last_name='Tabi',
                 email='serveur2@enspy.cm', password='Demo@2026!', role='serveur'),
            dict(username='stock1', first_name='Éric', last_name='Nkodo',
                 email='stock@enspy.cm', password='Demo@2026!', role='gestionnaire_stock'),
            dict(username='livreur1', first_name='Bruno', last_name='Essono',
                 email='livreur1@enspy.cm', password='Demo@2026!', role='livreur'),
            dict(username='livreur2', first_name='Alain', last_name='Mba',
                 email='livreur2@enspy.cm', password='Demo@2026!', role='livreur'),
        ]
        created = 0
        for data in demo_users:
            pwd = data.pop('password')
            if not User.objects.filter(username=data['username']).exists():
                u = User(**data)
                u.set_password(pwd)
                u.save()
                created += 1
        if created:
            self.stdout.write(self.style.SUCCESS(
                f'✓ {created} comptes de test créés (mot de passe: Demo@2026!).'
            ))
            self.stdout.write('')
            self.stdout.write('  🔑 Comptes disponibles :')
            self.stdout.write('  admin          / Admin@2026!  → Administrateur')
            self.stdout.write('  directeur      / Demo@2026!   → Directeur')
            self.stdout.write('  chef           / Demo@2026!   → Chef Cuisinier')
            self.stdout.write('  cuisinier1     / Demo@2026!   → Cuisinier')
            self.stdout.write('  serveur1       / Demo@2026!   → Serveur')
            self.stdout.write('  stock1         / Demo@2026!   → Gestionnaire Stock')
            self.stdout.write('  livreur1       / Demo@2026!   → Livreur')
        else:
            self.stdout.write('  Comptes de test déjà présents.')

    # ── Tâches cuisine de démo ─────────────────────────────────────────────
    def _create_demo_taches(self):
        """Crée des tâches de démonstration pour la gestion cuisine."""
        try:
            from cuisine.models import TacheCuisine
            chef = User.objects.filter(role='chef_cuisinier').first()
            cuisinier1 = User.objects.filter(role='cuisinier', username='cuisinier1').first()
            cuisinier2 = User.objects.filter(role='cuisinier', username='cuisinier2').first()

            if not chef or TacheCuisine.objects.exists():
                return

            taches = [
                dict(titre='Préparer le fond de volaille',
                     description='Préparer 5 litres de fond de volaille pour les sauces du soir.',
                     priorite='haute', cuisinier=cuisinier1, chef=chef),
                dict(titre='Découpe des légumes du jour',
                     description='Julienne et brunoise pour les garnitures.',
                     priorite='normale', cuisinier=cuisinier1, chef=chef),
                dict(titre='Préparation desserts',
                     description='Mousse au chocolat x20 portions pour le service du soir.',
                     priorite='normale', cuisinier=cuisinier2, chef=chef),
                dict(titre='Mise en place sauce ndolé',
                     description='Préparer la sauce ndolé avec les épices fraîches.',
                     priorite='urgente', cuisinier=cuisinier2, chef=chef),
            ]
            for data in taches:
                TacheCuisine.objects.create(**data)
            self.stdout.write(self.style.SUCCESS(f'✓ {len(taches)} tâches cuisine de démo créées.'))
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'  Tâches cuisine ignorées: {e}'))

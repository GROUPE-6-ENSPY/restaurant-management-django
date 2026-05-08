"""
Management command: seed_data
Initialise les données de base : superadmin, rôles, catégories, tables, postes.
Usage : python manage.py seed_data
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()


class Command(BaseCommand):
    help = 'Crée les données initiales pour le restaurant ENSPY'

    def handle(self, *args, **options):
        with transaction.atomic():
            self._create_superadmin()
            self._create_categories()
            self._create_tables()
            self._create_postes()
            self._create_demo_users()

    # ──────────────────────────────────────────────────────────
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

    def _create_postes(self):
        from rh.models import Poste
        postes = [
            ('Directeur', 800000), ('Chef Cuisinier', 500000),
            ('Cuisinier', 350000), ('Serveur', 250000),
            ('Caissier', 280000), ('Gestionnaire Stock', 300000),
            ('Livreur', 220000), ('Agent d\'entretien', 200000),
        ]
        for titre, salaire in postes:
            Poste.objects.get_or_create(titre=titre, defaults={'salaire_base': salaire})
        self.stdout.write(self.style.SUCCESS(f'✓ {len(postes)} postes créés.'))

    def _create_demo_users(self):
        demo_users = [
            dict(username='directeur', first_name='Jean', last_name='Kamga',
                 email='directeur@enspy.cm', password='Demo@2026!', role='directeur'),
            dict(username='chef', first_name='Marie', last_name='Biya',
                 email='chef@enspy.cm', password='Demo@2026!', role='chef_cuisinier'),
            dict(username='serveur1', first_name='Paul', last_name='Mbarga',
                 email='serveur1@enspy.cm', password='Demo@2026!', role='serveur'),
            dict(username='caissier1', first_name='Aïcha', last_name='Diallo',
                 email='caissier@enspy.cm', password='Demo@2026!', role='caissier'),
            dict(username='stock1', first_name='Éric', last_name='Nkodo',
                 email='stock@enspy.cm', password='Demo@2026!', role='gestionnaire_stock'),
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
            self.stdout.write(self.style.SUCCESS(f'✓ {created} utilisateurs démo créés (mot de passe: Demo@2026!).'))
        else:
            self.stdout.write('  Utilisateurs démo déjà présents.')
        self.stdout.write(self.style.SUCCESS('\n🎉 Initialisation terminée ! Lancez : python manage.py runserver'))

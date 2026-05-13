from django.db import models
from django.contrib.auth.models import AbstractUser

class CustomUser(AbstractUser):
    ROLE_CHOICES = [
        ('CMO', 'Marketing Officer'),
        ('CFO', 'Financial Officer'),
        ('CIO', 'Technical Officer'),
    ]
    role = models.CharField(max_length=3, choices=ROLE_CHOICES, default='CMO', db_column='Role')
    
    # On utilise l'email comme identifiant unique
    email = models.EmailField(unique=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    def __str__(self):
        return f"{self.email} ({self.role})"

    class Meta:
        db_table = 'auth_user'

# On peut supprimer UserProfile car le rôle est maintenant intégré

class DimUser(models.Model):
    id = models.AutoField(primary_key=True, db_column='ID_User')
    nom = models.CharField(max_length=255, db_column='Nom')
    prenom = models.CharField(max_length=255, db_column='Prenom')
    mail = models.EmailField(max_length=255, db_column='Email')
    motdepasse = models.CharField(max_length=255, db_column='MotDePasse')
    role = models.CharField(max_length=50, db_column='Role')

    class Meta:
        db_table = 'dim_user'
        managed = False

class ArtisanProduct(models.Model):
    # Strict mapping to real SSMS 'dim_produit' columns
    id = models.AutoField(primary_key=True, db_column='ID_Produit')
    reference = models.CharField(max_length=255, db_column='Reference_Produit', null=True, blank=True)
    name = models.CharField(max_length=255, db_column='Nom_Produit')
    category = models.CharField(max_length=100, db_column='Categorie')
    subcategory = models.CharField(max_length=100, db_column='Sous_Categorie', null=True, blank=True)

    class Meta:
        db_table = 'dim_produit'
        managed = False  # Critical: Do not let Django try to modify this table

    # Virtual properties for UI compatibility (Storefront/Executive Hub)
    @property
    def price(self):
        return "45.0" # Placeholder or can be joined later

    @property
    def image(self):
        return "https://images.unsplash.com/photo-1549646849-0fa4b11f71df"

    @property
    def rating(self):
        return 5.0

    @property
    def desc(self):
        return "Authentique artisanat tunisien."

    def __str__(self):
        return self.name

class DimClient(models.Model):
    id = models.AutoField(primary_key=True, db_column='ID_Client')
    nom = models.CharField(max_length=255, db_column='Nom', null=True)
    prenom = models.CharField(max_length=255, db_column='Prenom', null=True)
    ville = models.CharField(max_length=255, db_column='Ville', null=True)
    
    class Meta:
        db_table = 'dim_client'
        managed = False

    def __str__(self):
        return f"{self.prenom} {self.nom}"

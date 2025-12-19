from django.db import models

# Create your models here.
class Abonnement(models.Model):
    abonnement_id = models.AutoField(primary_key=True)
    TYPE_CHOICES = [
        ('mensuel', 'Mensuel'),
        ('trimestriel', 'Trimestriel'),
        ('annuel', 'Annuel'),
    ]

    nom = models.CharField(max_length=100)
    type_abonnement = models.CharField(max_length=20, choices=TYPE_CHOICES)
    prix = models.DecimalField(max_digits=6, decimal_places=2)
    statut = models.BooleanField(default=True)  # True = Actif, False = Inactif
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self):
        return f"{self.nom} - {self.type_abonnement} - {'Actif' if self.statut else 'Inactif'}"
   
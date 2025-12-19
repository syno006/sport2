from django.conf import settings
from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from .models import *


class Feedback(models.Model):
   
    TYPE_CHOICES = [
        ("avis", "Avis"),
        ("reclamation", "Réclamation"),
    ]


    PRIORITE_CHOICES = [
        ("basse", "Basse"),
        ("moyenne", "Moyenne"),
        ("haute", "Haute"),
    ]

    
    STATUT_CHOICES = [
        ("nouveau", "Nouveau"),
        ("en_cours", "En cours"),
        ("resolu", "Résolu"),
    ]

    CIBLE_CHOICES = [
        ("salle", "Salle / club"),
        ("coach", "Coach"),
        ("seance", "Séance / cours"),
        ("materiel", "Matériel"),
        ("application", "Application / site"),
        ("autre", "Autre"),
    ]

 
    user = models.ForeignKey(
        "UserApp.User",
        on_delete=models.CASCADE,
        related_name="feedbacks",
    )

  
    auteur = models.CharField(max_length=150)

    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    description = models.TextField()
    priorite = models.CharField(max_length=20, choices=PRIORITE_CHOICES)

    # note seulement si type = "avis"
    note = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
    )

    statut = models.CharField(
        max_length=20,
        choices=STATUT_CHOICES,
        default="nouveau",
    )

    cible = models.CharField(
        max_length=20,
        choices=CIBLE_CHOICES,
    )

    date_creation = models.DateField(auto_now_add=True)

    class Meta:
        ordering = ["-date_creation"]

    def __str__(self):
        return f"{self.type} - {self.auteur}"

    def clean(self):
        # note obligatoire si avis
        if self.type == "avis" and self.note is None:
            raise ValidationError({"note": "La note (1..5) est obligatoire pour un avis."})
        # note interdite si réclamation
        if self.type == "reclamation" and self.note is not None:
            raise ValidationError({"note": "La note doit être vide pour une réclamation."})


# Create your models here.
from django.db import models
from UserApp.models import User    
from django.core.validators import RegexValidator, MaxValueValidator,MinValueValidator
from django.utils import timezone
from django.core.exceptions import ValidationError

from django.http import JsonResponse


nom_validators=RegexValidator(
    regex=r'^[A-Za-z\s_-]+$', #r pour raw string cad ignorer les caractères d'échappement \s pour espace et - pour tiret
    # + pour indiquer que le motif peut se répéter une ou plusieurs fois
    message='Name must contain only letters, spaces, and hyphens.'

)

app_name = 'CoursApp'
# Create your models here.

class Cours(models.Model):
    id_int = models.AutoField(primary_key=True, unique=True, editable=False)

    nom = models.CharField(max_length=100,validators=[nom_validators])

    description=models.TextField(max_length=200)


    date=models.DateField()

    dateHeureDebut = models.DateTimeField(verbose_name="Date et Heure de Début")
    dateHeureFin = models.DateTimeField(verbose_name="Date et Heure de Fin")
    capaciteMax=models.PositiveBigIntegerField(default=10, validators= [MinValueValidator(1), MaxValueValidator(15)])
    statut = models.CharField(max_length=20, choices=[
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('complet', 'Complet')
    ], verbose_name="Statut du cours")


    niveau=models.CharField(max_length=30,choices=[('Débutant', 'Débutant'), ('Intermédiaire', 'Intermédiaire'), ('Avancé', 'Avancé')], default="Débutant")


    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    
    
      
    def __str__(self):
        return self.nom
    
    def ajouter(self):
        self.save()
        return self
    
    def afficher(self):
        return Cours.objects.all()
    
    def supprimer(self):
        self.delete()
    
    def modifier(self, **kwargs):
        for field, value in kwargs.items():
            setattr(self, field, value)
        self.save()
        return self


    def clean(self):
        super().clean()
        today = timezone.localdate()

        # 🔹 Vérifie si la date est dans le futur
        if self.date is not None and self.date < today:
            raise ValidationError("La date du cours doit être strictement postérieure à la date d’aujourd’hui.")

        # 🔹 Vérifie la cohérence des heures (si besoin)
        if self.dateHeureDebut and self.dateHeureFin and self.dateHeureDebut > self.dateHeureFin:
            raise ValidationError("L’heure de début doit être postérieure à l’heure de fin.")
        
 
    def available_spots(self):
        """Calculate available spots dynamically"""
        from django.db.models import Count, Q
        confirmed_count = self.reservations.filter(statut='confirme').count()
        return self.capaciteMax - confirmed_count



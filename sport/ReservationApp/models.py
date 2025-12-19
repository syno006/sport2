from django.db import models
from django.contrib.auth.models import User
import os
from django.conf import settings
from datetime import datetime
from CoursApp.models import Cours
    


  

class Reservation(models.Model):
    STATUT_CHOICES = [
        ('confirme', 'Confirmé'),
        ('annule', 'Annulé'),
        ('en_attente', 'En attente'),
    ]
    
    id1 = models.AutoField(primary_key=True, verbose_name="ID Réservation")
    dateReservation = models.DateTimeField(auto_now_add=True, verbose_name="Date de Réservation")
    heureDebut = models.DateTimeField(verbose_name="Heure de Début")  # CORRECTED
    heurefin = models.DateTimeField(verbose_name="Heure de Fin")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    typeCours = models.CharField(max_length=50, verbose_name="Type de Cours")
    pdfURL = models.URLField(max_length=500, blank=True, verbose_name="URL du PDF")  # CORRECTED
    
    # Relationships
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    cours = models.ForeignKey('CoursApp.Cours', on_delete=models.CASCADE, related_name='reservations')
    
    def __str__(self):
        return f"Réservation {self.id1} - {self.typeCours}"
    
    def orderReservation(self):
        """Créer une nouvelle réservation"""
        self.save()
        return self
    
    def updateReservation(self, **kwargs):
        """Modifier la réservation"""
        for field, value in kwargs.items():
            setattr(self, field, value)
        self.save()
        return self
    
    def consulterReservation(self):
        """Consulter les détails de la réservation"""
        return self
    
    def supprimerReservation(self):
        """Supprimer la réservation"""
        self.delete()
    
    def genererPDF(self):
        """Générer un PDF de la réservation et retourner l'URL"""
        # This method can now be used for internal PDF generation
        # The download will be handled by the view
        pdf_filename = f"reservation_{self.id1}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf_url = f"{settings.MEDIA_URL}pdfs/{pdf_filename}"
        self.pdfURL = pdf_url
        self.save()
    
        return pdf_url

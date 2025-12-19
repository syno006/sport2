from django.contrib import admin
from .models import Feedback
from django.db.models import Count
from django.db.models import Count, Avg
from django.utils import timezone
from datetime import timedelta
from django.urls import path
from django.shortcuts import render
@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ("date_creation", "auteur", "type", "priorite", "statut", "cible")
    list_filter = ("type", "priorite", "statut", "cible", "date_creation")
    search_fields = ("auteur", "description")

 # Mini statistiques dans la liste
    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        
        # Statistiques rapides
        extra_context['total_feedbacks'] = Feedback.objects.count()
        extra_context['total_avis'] = Feedback.objects.filter(type='avis').count()
        extra_context['total_reclamations'] = Feedback.objects.filter(type='reclamation').count()
        extra_context['reclamations_urgentes'] = Feedback.objects.filter(
            type='reclamation', 
            statut='nouveau',
            priorite='haute'
        ).count()
        
        return super().changelist_view(request, extra_context=extra_context)
       # Ajouter l'URL pour les statistiques
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('statistiques/', 
                 self.admin_site.admin_view(self.statistiques_view),
                 name='feedback_statistiques'),
        ]
        return custom_urls + urls
    
    def statistiques_view(self, request):
        """Vue des statistiques complètes"""
        
        # === STATISTIQUES GLOBALES ===
        total_feedbacks = Feedback.objects.count()
        total_avis = Feedback.objects.filter(type='avis').count()
        total_reclamations = Feedback.objects.filter(type='reclamation').count()
        # === PAR TYPE ===
        stats_par_type = Feedback.objects.values('type').annotate(
            total=Count('id')
        ).order_by('-total')
        
        # === PAR STATUT ===
        stats_par_statut = Feedback.objects.values('statut').annotate(
            total=Count('id')
        ).order_by('-total')
        
        # === PAR PRIORITÉ ===
        stats_par_priorite = Feedback.objects.values('priorite').annotate(
            total=Count('id')
        ).order_by('-total')
                # === PAR CIBLE ===
        stats_par_cible = Feedback.objects.values('cible').annotate(
            total=Count('id')
        ).order_by('-total')
        
        # === AVIS DÉTAILLÉS ===
        avis_nouveau = Feedback.objects.filter(type='avis', statut='nouveau').count()
        avis_en_cours = Feedback.objects.filter(type='avis', statut='en_cours').count()
        avis_resolu = Feedback.objects.filter(type='avis', statut='resolu').count()
        # Note moyenne des avis
        note_moyenne = Feedback.objects.filter(type='avis', note__isnull=False).aggregate(
            moyenne=Avg('note')
        )['moyenne']
        if note_moyenne:
            note_moyenne = round(note_moyenne, 2)
        
        # === RÉCLAMATIONS DÉTAILLÉES ===
        reclamations_nouveau = Feedback.objects.filter(type='reclamation', statut='nouveau').count()
        reclamations_en_cours = Feedback.objects.filter(type='reclamation', statut='en_cours').count()
        reclamations_resolues = Feedback.objects.filter(type='reclamation', statut='resolu').count()
        
        # Par priorité
        reclamations_haute = Feedback.objects.filter(type='reclamation', priorite='haute').count()
        reclamations_moyenne = Feedback.objects.filter(type='reclamation', priorite='moyenne').count()
        reclamations_basse = Feedback.objects.filter(type='reclamation', priorite='basse').count()
         # Réclamations urgentes (haute priorité + nouveau)
        reclamations_urgentes = Feedback.objects.filter(
            type='reclamation',
            statut='nouveau',
            priorite='haute'
        ).count()
        
        # === TAUX ===
        if total_reclamations > 0:
            taux_resolution = round((reclamations_resolues / total_reclamations) * 100, 2)
        else:
            taux_resolution = 0
        
        if total_feedbacks > 0:
            pourcentage_avis = round((total_avis / total_feedbacks) * 100, 1)
            pourcentage_reclamations = round((total_reclamations / total_feedbacks) * 100, 1)
        else:
            pourcentage_avis = 0
            pourcentage_reclamations = 0
        
        # === STATISTIQUES TEMPORELLES (30 jours) ===
        date_limite = timezone.now().date() - timedelta(days=30)
        feedbacks_recents = Feedback.objects.filter(date_creation__gte=date_limite).count()
        avis_recents = Feedback.objects.filter(type='avis', date_creation__gte=date_limite).count()
        reclamations_recentes = Feedback.objects.filter(type='reclamation', date_creation__gte=date_limite).count()
               # === AVIS PAR CIBLE (NOUVEAU) ===
        avis_par_cible = Feedback.objects.filter(type='avis').values('cible').annotate(
        total=Count('id')
        ).order_by('-total')
    
    # Calculer pourcentages
        avis_cible_list = []
        for item in avis_par_cible:
            pourcentage = round((item['total'] / total_avis) * 100, 1) if total_avis > 0 else 0
            avis_cible_list.append({
            'cible': item['cible'],
            'total': item['total'],
            'pourcentage': pourcentage
        })
        context = {
            **self.admin_site.each_context(request),
            'title': 'Statistiques des Feedbacks',
            'opts': self.model._meta,
             # Globales
            'total_feedbacks': total_feedbacks,
            'total_avis': total_avis,
            'total_reclamations': total_reclamations,
            'pourcentage_avis': pourcentage_avis,
            'pourcentage_reclamations': pourcentage_reclamations,
            
            # Répartitions
            'stats_par_type': stats_par_type,
            'stats_par_statut': stats_par_statut,
            'stats_par_priorite': stats_par_priorite,
            'stats_par_cible': stats_par_cible,
            # Avis
            #'avis_nouveau': avis_nouveau,
            #"'avis_en_cours': avis_en_cours,
            #'avis_resolu': avis_resolu,
            #'note_moyenne': note_moyenne,
            'note_moyenne': note_moyenne,
            'total_avis': total_avis,
             'avis_par_cible': avis_cible_list,  # NOUVEAU
        
            
            # Réclamations
            'reclamations_nouveau': reclamations_nouveau,
            'reclamations_en_cours': reclamations_en_cours,
            'reclamations_resolues': reclamations_resolues,
            'reclamations_haute': reclamations_haute,
            'reclamations_moyenne': reclamations_moyenne,
            'reclamations_basse': reclamations_basse,
            'reclamations_urgentes': reclamations_urgentes,
            'taux_resolution': taux_resolution,
              
            # Temporelles
            'feedbacks_recents': feedbacks_recents,
            'avis_recents': avis_recents,
            'reclamations_recentes': reclamations_recentes,
        }
        
        return render(request, 'admin/FeedbackApp/feedback_statistiques.html', context)
    
    

# Register your models here.


# Register your models here.

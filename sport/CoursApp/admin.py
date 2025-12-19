from django.contrib import admin
from .models import Cours

@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    # Champs à afficher dans la liste principale
    list_display = ('nom', 'date', 'dateHeureDebut', 'dateHeureFin', 'capaciteMax', 'niveau', 'statut')
    
    # Champs cliquables pour accéder au détail
    list_display_links = ('nom',)
    
    # Champs sur lesquels on peut filtrer
    list_filter = ('niveau', 'date')
    
    # Champs sur lesquels on peut effectuer une recherche
    search_fields = ('nom', 'description')
    
    # Organisation des champs dans le formulaire de création/édition
    fieldsets = (
        (None, {
            'fields': ('nom', 'description', 'date', 'dateHeureDebut', 'dateHeureFin', 'capaciteMax', 'niveau', 'statut')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
    
        }),
    )
    
    # Champs en lecture seule
    readonly_fields = ('created_at', 'updated_at')

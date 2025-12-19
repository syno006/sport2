from django.contrib import admin
from .models import Abonnement

@admin.register(Abonnement)
class AbonnementAdmin(admin.ModelAdmin):
    # Displaying the list of abonnements in a structured format
    list_display = ('nom', 'type_abonnement', 'prix', 'statut', 'created_at', 'updated_at')
   
    # Ordering the list by 'created_at' in descending order
    ordering = ('-created_at',)

    # Filtering options for 'type_abonnement' and 'statut'
    list_filter = ('type_abonnement', 'statut')

    # Search functionality for 'nom' and 'type_abonnement'
    search_fields = ('nom', 'type_abonnement')

    # Grouping the form fields into sections for better organization
    fieldsets = (
        ("Informations générales", {
            "fields": ("nom", "type_abonnement", "prix", "statut"),
        }),
        # Don't include 'created_at' and 'updated_at' in the editable fields
    )

    # Making the 'abonnement_id', 'created_at', and 'updated_at' fields read-only
    readonly_fields = ('abonnement_id', 'created_at', 'updated_at')

    # Adding date hierarchy to filter records by 'created_at'
    date_hierarchy = 'created_at'

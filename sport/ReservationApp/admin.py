from django.contrib import admin
from .models import Reservation

@admin.register(Reservation)
class ReservationAdmin(admin.ModelAdmin):
    list_display = ['id1', 'user', 'cours', 'dateReservation', 'statut']
    list_filter = ['statut', 'dateReservation']
    search_fields = ['user__username', 'cours__nom']
    
    # DISABLE create, edit, delete
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False
    
    def has_delete_permission(self, request, obj=None):
        return False
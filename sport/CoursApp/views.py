from django.shortcuts import render
from .models import Cours
from django.views.generic import ListView
from django.http import JsonResponse
from ReservationApp.models import Reservation
from django.utils import timezone as tz  # Rename to avoid conflict


class CoursListView(ListView):
    model = Cours
    context_object_name = 'liste_Cours'
    ordering = ['date']
    template_name = 'Cours/liste_Cours.html'
    
    def get_queryset(self):
        # Get active courses in the future
        queryset = Cours.objects.filter(
            statut='actif',
            dateHeureDebut__gt=tz.now()  # Use tz instead of timezone
        ).order_by('date')
        
        # Add available spots to each course
        for course in queryset:
            confirmed_count = Reservation.objects.filter(
                cours=course, 
                statut='confirme'
            ).count()
            course.available_spots = course.capaciteMax - confirmed_count
        
        return queryset


def cours_events(request):
    events = []
    for c in Cours.objects.all():
        # Use dateHeureDebut and dateHeureFin for calendar
        if c.dateHeureDebut and c.dateHeureFin:
            events.append({
                "id": c.id_int,
                "title": c.nom,
                "start": c.dateHeureDebut.isoformat(),
                "end": c.dateHeureFin.isoformat(),
                "description": c.description,
                "capaciteMax": c.capaciteMax,
                "niveau": c.niveau,
            })
    return JsonResponse(events, safe=False)


def calendrier_page(request):
    return render(request, "calendrier.html")
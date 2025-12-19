from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponse
from django.template.loader import render_to_string
from django.utils import timezone
from django.db.models import Count, Q
from django.db import models
import os
from django.conf import settings
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
from django.utils import timezone
import pytz

from .models import Reservation
from CoursApp.models import Cours 
from .forms import ReservationForm, ReservationUpdateForm

@login_required
def reservation_list(request):
    """Show user's reservations with modify/delete/pdf buttons"""
    reservations = Reservation.objects.filter(user=request.user).order_by('-dateReservation')
    return render(request, 'reservations/reservation_list.html', {'reservations': reservations})

@login_required
def available_courses(request):
    """Show available courses for reservation"""
    # Get courses with available capacity
    courses = Cours.objects.filter(
        statut='actif',
        dateHeureDebut__gt=timezone.now()
    ).annotate(
        confirmed_count=Count('reservations', filter=Q(reservations__statut='confirme'))
    )
    
    # Add available_spots to each course
    for course in courses:
        course.available_spots = course.capaciteMax - course.confirmed_count
    
    return render(request, 'reservations/available_courses.html', {'courses': courses})

@login_required
def reservation_create(request, course_id):
    """Create reservation for a specific course"""
    course = get_object_or_404(Cours, id_int=course_id)
    
    # Check capacity using the same logic as available_courses
    confirmed_count = course.reservations.filter(statut='confirme').count()
    if confirmed_count >= course.capaciteMax:
        messages.error(request, f'Désolé, le cours "{course.nom}" est maintenant complet!')
        return redirect('available_courses')
    
    # Check if user already reserved this course
    existing = Reservation.objects.filter(user=request.user, cours=course).exists()
    if existing:
        messages.warning(request, f'Vous avez déjà réservé le cours "{course.nom}"')
        return redirect('ReservationApp:reservation_list')    
    # Create reservation
    reservation = Reservation(
        user=request.user,
        cours=course,
        heureDebut=course.dateHeureDebut,  # Use course times
        heurefin=course.dateHeureFin,      # Use course times
        typeCours=course.nom,              # Auto-fill from course
        statut='confirme'
    )
    reservation.orderReservation()
    
    messages.success(request, f'Réservation créée pour "{course.nom}"!')
    return redirect('ReservationApp:reservation_list')
@login_required
def reservation_update(request, pk):
    """Update reservation status only"""
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    
    # Store old status to check if we're changing from confirmed to cancelled
    old_status = reservation.statut
    
    if request.method == 'POST':
        form = ReservationUpdateForm(request.POST, instance=reservation)
        if form.is_valid():
            new_status = form.cleaned_data['statut']
            
            # Update the reservation
            reservation.updateReservation(statut=new_status)
            
            # If changing from 'confirme' to 'annule', free up a spot
            if old_status == 'confirme' and new_status == 'annule':
                messages.success(request, f'Réservation annulée. Une place est maintenant disponible pour le cours "{reservation.cours.nom}"')
            else:
                status_display = dict(Reservation.STATUT_CHOICES).get(new_status)
                messages.success(request, f'Statut changé à: {status_display}')
                
            return redirect('ReservationApp:reservation_list')
    else:
        form = ReservationUpdateForm(instance=reservation)
    
    return render(request, 'reservations/reservation_update.html', {
        'form': form,
        'reservation': reservation
    })

@login_required
def reservation_delete(request, pk):
    """Delete reservation"""
    reservation = get_object_or_404(Reservation, pk=pk, user=request.user)
    
    # Store course info for message
    course_name = reservation.cours.nom
    was_confirmed = reservation.statut == 'confirme'
    
    if request.method == 'POST':
        reservation.supprimerReservation()
        
        if was_confirmed:
            messages.success(request, f'Réservation supprimée. Une place est maintenant disponible pour le cours "{course_name}"')
        else:
            messages.success(request, 'Réservation supprimée avec succès!')
            
        return redirect('ReservationApp:reservation_list')
    
    return render(request, 'reservations/reservation_confirm_delete.html', {'reservation': reservation})

@login_required
def generate_reservation_pdf(request, reservation_id):
    reservation = get_object_or_404(Reservation, id1=reservation_id)
    
    # Create PDF buffer
    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=letter)
    
    # Set up PDF content
    p.setFont("Helvetica-Bold", 16)
    p.drawString(100, 750, "Confirmation de Réservation")
    
    p.setFont("Helvetica", 12)
    y_position = 700
    
    # Format dates with Tunisia timezone
    from django.utils import timezone
    import pytz
    
    # Set to Tunisia timezone
    tunis_tz = pytz.timezone('Africa/Tunis')
    now = timezone.now().astimezone(tunis_tz)
    
    p.drawString(100, y_position, f"Réservation ID: {reservation.id1}")
    y_position -= 20
    
    p.drawString(100, y_position, f"Type de Cours: {reservation.typeCours}")
    y_position -= 20
    
    # Convert reservation dates to Tunisia timezone
    date_reservation_tunis = reservation.dateReservation.astimezone(tunis_tz)
    heure_debut_tunis = reservation.heureDebut.astimezone(tunis_tz)
    heure_fin_tunis = reservation.heurefin.astimezone(tunis_tz)
    
    p.drawString(100, y_position, f"Date de Réservation: {date_reservation_tunis.strftime('%d/%m/%Y %H:%M')}")
    y_position -= 20
    
    p.drawString(100, y_position, f"Heure de Début: {heure_debut_tunis.strftime('%d/%m/%Y %H:%M')}")
    y_position -= 20
    
    p.drawString(100, y_position, f"Heure de Fin: {heure_fin_tunis.strftime('%d/%m/%Y %H:%M')}")
    y_position -= 20
    
    p.drawString(100, y_position, f"Statut: {reservation.get_statut_display()}")
    y_position -= 20
    
    p.drawString(100, y_position, f"Client: {reservation.user.get_full_name() or reservation.user.username}")
    y_position -= 40
    
    # Add footer with current Tunisia time
    p.drawString(100, y_position, "Merci pour votre réservation!")
    y_position -= 20
    p.drawString(100, y_position, f"Généré le: {now.strftime('%d/%m/%Y %H:%M')}")
    
    p.showPage()
    p.save()
    
    buffer.seek(0)
    
    # Return as downloadable PDF
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="reservation_{reservation.id1}.pdf"'
    
    return response
from django.urls import path
from . import views

app_name = 'ReservationApp'

urlpatterns = [
    path('', views.reservation_list, name='reservation_list'),
    path('courses/', views.available_courses, name='available_courses'),
    path('create/<int:course_id>/', views.reservation_create, name='reservation_create'),
    path('<int:pk>/update/', views.reservation_update, name='reservation_update'),
    path('<int:pk>/delete/', views.reservation_delete, name='reservation_delete'),
    path('<int:reservation_id>/pdf/', views.generate_reservation_pdf, name='generate_pdf'),]

from django.urls import path
from . import views

app_name = 'CoursApp'
urlpatterns =[
    path('liste_Cours/' ,views.CoursListView.as_view(),name='liste_Cours'),
    path('api/cours/', views.cours_events, name='cours_events'),
    path('calendrier/', views.calendrier_page, name='calendrier'),
    
]
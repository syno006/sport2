
from django.urls import path
from .views import *
urlpatterns = [
    path('liste/', AbonnementList.as_view(), name='abonnement_liste'),
 
]
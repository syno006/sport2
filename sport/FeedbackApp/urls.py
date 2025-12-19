# gestionfb/urls.py
from django.urls import path
from .views import * 


#app_name = "FeedbackApp"
app_name = "gestionfb"
urlpatterns = [
    path("", FeedbackListView.as_view(), name="afficher"),
    path("ajouter/", FeedbackCreateView.as_view(), name="ajouter"),
    path("<int:pk>/", FeedbackDetailView.as_view(), name="detail"),
    path("<int:pk>/modifier/", FeedbackUpdateView.as_view(), name="modifier"),
    path("<int:pk>/supprimer/", FeedbackDeleteView.as_view(), name="supprimer"),
   
]

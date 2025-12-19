from django.shortcuts import render
from .models import Abonnement
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin


def all_abonnements(request):
    abonnements = Abonnement.objects.all()
    return render(request, 'abonnement/liste.html', {'liste': abonnements})

class AbonnementList(LoginRequiredMixin, DetailView):
    model = Abonnement
    context_object_name = 'liste'
    template_name = 'abonnement/liste.html'

    def get_object(self, queryset=None):
        # Retourne l'abonnement du user connecté
        return self.request.user.abonnement
class AbonnementDetails(DetailView):
    model = Abonnement
    context_object_name = 'abonnement'
    template_name = 'abonnement/details.html'

class AbonnementCreate(CreateView):
    model = Abonnement

    template_name = 'abonnement/abonnement_form.html'
    success_url = reverse_lazy('abonnement_liste')
class AbonnementUpdate(UpdateView):
    model = Abonnement

    template_name = 'abonnement/abonnement_form.html'
    success_url = reverse_lazy('abonnement_liste')
class AbonnementDelete(DeleteView):
    model = Abonnement
    template_name = 'abonnement/abonnement_confirm_delete.html'
    fields = "__all__"
    success_url = reverse_lazy('abonnement_liste')


# Create your views here.

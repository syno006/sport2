from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Feedback
from .forms import FeedbackForm
from django.contrib.auth import logout
from django.shortcuts import redirect

class FeedbackListView(LoginRequiredMixin, ListView):
  
    model = Feedback
    template_name = "gestionfb/feedback_list.html"
    context_object_name = "feedbacks"
    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        # si c'est un staff (admin), il voit tout
        if user.is_staff:
            return qs
        # sinon il voit seulement ses feedbacks
        return qs.filter(user=user)

class FeedbackDetailView(LoginRequiredMixin, DetailView):
    """Tous les utilisateurs connectés peuvent voir le détail."""
    model = Feedback
    template_name = "gestionfb/feedback_detail.html"
    context_object_name = "feedback"


class FeedbackCreateView(LoginRequiredMixin, CreateView):
    """Tout utilisateur connecté peut ajouter un feedback."""
    model = Feedback
    form_class = FeedbackForm
    template_name = "gestionfb/feedback_form.html"
    success_url = reverse_lazy("gestionfb:afficher")

    def form_valid(self, form):
        obj = form.save(commit=False)
        obj.user = self.request.user
        obj.auteur = self.request.user.get_full_name() or self.request.user.username
        obj.save()
        messages.success(self.request, "Feedback ajouté.")
        return super().form_valid(form)


class OwnerRequiredMixin(UserPassesTestMixin):
   
    def test_func(self):
        obj = self.get_object()
        return obj.user_id == self.request.user.id


class OwnerOrStaffRequiredMixin(UserPassesTestMixin):
    """Autoriser le créateur ou un admin/staff."""
    def test_func(self):
        obj = self.get_object()
        return self.request.user.is_staff or obj.user_id == self.request.user.id


class FeedbackUpdateView(LoginRequiredMixin, OwnerOrStaffRequiredMixin, UpdateView):
    
    model = Feedback
    form_class = FeedbackForm
    template_name = "gestionfb/feedback_form.html"
    success_url = reverse_lazy("gestionfb:afficher")

    def form_valid(self, form):
        messages.success(self.request, "Feedback modifié.")
        return super().form_valid(form)


class FeedbackDeleteView(LoginRequiredMixin, OwnerOrStaffRequiredMixin, DeleteView):
    """Créateur OU admin peuvent supprimer."""
    model = Feedback
    template_name = "gestionfb/feedback_confirm_delete.html"
    success_url = reverse_lazy("gestionfb:afficher")

    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "Feedback supprimé.")
        return super().delete(request, *args, **kwargs)


def logout_view(request):
    logout(request)
    return redirect("login")
# Create your views here.

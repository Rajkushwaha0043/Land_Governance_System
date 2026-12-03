from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import LoginForm, ProfileForm, RegisterForm

class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "accounts/register.html"
    success_url = reverse_lazy("home")
    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response

class AppLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm

class AppLogoutView(LogoutView):
    next_page = "/"

@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "accounts/profile.html", {"form": form})

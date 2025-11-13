from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from .forms import RegisterForm
from django.contrib.auth.decorators import login_required
from recipes.models import Recipe

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, "registration/register.html", {"form": form})

@login_required
def profile(request):
    user_recipes = Recipe.objects.filter(author=request.user).order_by('-created_at')
    return render(request, 'accounts/profile.html', {'user_recipes': user_recipes})


def custom_logout(request):
    logout(request)
    return redirect('home')

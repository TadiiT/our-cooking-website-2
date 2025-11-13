from django.shortcuts import get_object_or_404, redirect, render
from .models import Recipe
from .forms import RecipeForm
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from .models import Recipe, Comment
from .forms import CommentForm

def home(request):
    recipes = Recipe.objects.all().order_by('-created_at')[:6]  # show latest 6
    return render(request, 'home.html', {'recipes': recipes})


def recipe_detail(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)
    comments = recipe.comments.all().order_by('-created_at')

    if request.method == 'POST':
        form = CommentForm(request.POST)
        if form.is_valid():
            comment = form.save(commit=False)
            comment.recipe = recipe
            comment.author = request.user
            comment.save()
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = CommentForm()

    return render(request, 'recipes/recipe_detail.html', {
        'recipe': recipe,
        'form': form,
        'comments': comments
    })

def category_list(request):
    categories = Recipe.CATEGORY_CHOICES
    return render(request, 'recipes/category_list.html', {'categories': categories})

def recipes_by_category(request, category_name):
    recipes = Recipe.objects.filter(category=category_name)
    return render(request, 'recipes/recipes_by_category.html', {
        'recipes': recipes,
        'category_name': category_name
    })

@login_required
def submit_recipe(request):
    if request.method == 'POST':
        form = RecipeForm(request.POST, request.FILES)
        if form.is_valid():
            recipe = form.save(commit=False)   # Don't save to DB yet
            recipe.author = request.user       # Assign current logged-in user
            recipe.save()                      # Now save
            return redirect('home')
    else:
        form = RecipeForm()
    return render(request, 'submit_recipe.html', {'form': form})


@login_required
def edit_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)

    if recipe.author != request.user:
        return HttpResponseForbidden("You are not allowed to edit this recipe.")

    if request.method == "POST":
        form = RecipeForm(request.POST, request.FILES, instance=recipe)
        if form.is_valid():
            form.save()
            return redirect('recipe_detail', pk=recipe.pk)
    else:
        form = RecipeForm(instance=recipe)

    return render(request, 'recipes/edit_recipe.html', {'form': form, 'recipe': recipe})

@login_required
def delete_recipe(request, pk):
    recipe = get_object_or_404(Recipe, pk=pk)

    if recipe.author != request.user:
        return HttpResponseForbidden("You are not allowed to delete this recipe.")

    if request.method == "POST":
        recipe.delete()
        return redirect('profile')  # or 'home'

    return render(request, 'recipes/delete_recipe.html', {'recipe': recipe})
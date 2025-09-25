from django.shortcuts import render, get_object_or_404, redirect
from .models import Pet, Adoption
from django.utils import timezone
from django.db.models import Q
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.conf import settings
import razorpay
from django.views.decorators.csrf import csrf_exempt

# ✅ Helper: Check if user is admin
def is_admin(user):
    return user.is_staff

# 🏠 Home Page View
def home(request):
    return render(request, 'adoption/home.html', {'now': timezone.now()})

# 🐾 View All Available Pets with Search + Filter
def pets(request):
    query = request.GET.get('q', '')
    species_filter = request.GET.get('species', '')

    pet_list = Pet.objects.filter(is_adopted=False)

    if query:
        pet_list = pet_list.filter(
            Q(name__icontains=query) | Q(breed__icontains=query)
        )

    if species_filter:
        pet_list = pet_list.filter(species__iexact=species_filter)

    all_species = Pet.objects.values_list('species', flat=True).distinct()

    return render(request, 'adoption/pets.html', {
        'pets': pet_list,
        'query': query,
        'species_filter': species_filter,
        'all_species': all_species,
        'total': pet_list.count(),
    })

# 🔍 View Individual Pet + Payment for Adoption
def pet_detail(request, pet_id):
    """
    Show pet details and adoption form (name + email).
    On POST, redirect to a mock payment page (no real payment gateway).
    """
    pet = get_object_or_404(Pet, id=pet_id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()

        if not name or not email:
            messages.error(request, "Please provide both name and email to adopt.")
            return redirect('pet_detail', pet_id=pet.id)

        # ✅ Pass amount correctly
        context = {
            "pet": pet,
            "adopter_name": name,
            "adopter_email": email,
            "amount": pet.price,   # this will now flow into {{ amount }}
        }
        return render(request, "adoption/payment.html", context)

    return render(request, 'adoption/pet_detail.html', {'pet': pet})


# ✅ Payment Success Callback
def payment_success(request, pet_id):
    """
    This endpoint simulates the payment success callback.
    It expects POST with 'name' and 'email' fields (from our mock_payment form).
    """
    pet = get_object_or_404(Pet, id=pet_id)

    if pet.is_adopted:
        messages.info(request, f"{pet.name} is already adopted.")
        return redirect('pets')

    if request.method != 'POST':
        messages.error(request, "Invalid access method for payment success.")
        return redirect('pet_detail', pet_id=pet.id)

    name = request.POST.get('name', 'Anonymous').strip()
    email = request.POST.get('email', '').strip()

    # Mark adopted and create record
    pet.is_adopted = True
    pet.save()

    Adoption.objects.create(
        pet=pet,
        adopter_name=name,
        adopter_email=email
    )

    messages.success(request, f"🎉 Payment received. You have successfully adopted {pet.name}!")
    return render(request, "adoption/success.html", {"pet": pet, "adopter_name": name})

# 📜 Adoption History View
def adoption_history(request):
    adoptions = Adoption.objects.select_related('pet').order_by('-adoption_date')
    return render(request, 'adoption/adoption_history.html', {'adoptions': adoptions})

# ❌ Delete ALL Adoption History
@login_required
@user_passes_test(is_admin)
def delete_adoption_history(request):
    Adoption.objects.all().delete()
    messages.success(request, "✅ All adoption history deleted successfully!")
    return redirect('adoption_history')

# ❌ Delete SINGLE Adoption Record
@login_required
@user_passes_test(is_admin)
def delete_single_adoption(request, adoption_id):
    adoption = get_object_or_404(Adoption, id=adoption_id)
    adoption.delete()
    messages.success(request, "🗑️ Adoption record deleted successfully!")
    return redirect('adoption_history')

# ❌ Delete Search History (Session Based)
def delete_search_history(request):
    if 'search_history' in request.session:
        del request.session['search_history']
        messages.success(request, "Search history cleared successfully!")
    else:
        messages.info(request, "No search history to clear.")
    return redirect('pets')

# 🔁 Toggle Pet Adoption Status (Undo or Re-Adopt)
def toggle_adoption(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    pet.is_adopted = not pet.is_adopted
    pet.save()
    return redirect('pet_detail', pet_id=pet.id)

# ✏️ Edit Pet View (Admin Only)
@login_required
@user_passes_test(is_admin)
def edit_pet(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    if request.method == 'POST':
        pet.name = request.POST.get('name')
        pet.species = request.POST.get('species')
        pet.breed = request.POST.get('breed')
        pet.age = request.POST.get('age')
        pet.gender = request.POST.get('gender')
        pet.description = request.POST.get('description')
        pet.is_adopted = 'is_adopted' in request.POST

        if 'image' in request.FILES:
            pet.image = request.FILES['image']

        pet.save()
        messages.success(request, f'{pet.name} updated successfully!')
        return redirect('pets')

    return render(request, 'adoption/edit_pet.html', {'pet': pet})

# ❌ Delete Pet View (Admin Only)
@login_required
@user_passes_test(is_admin)
def delete_pet(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    if request.method == 'POST':
        pet.delete()
        messages.success(request, f'🐾 {pet.name} was successfully deleted.')
        return redirect('pets')

    return render(request, 'adoption/confirm_delete.html', {'pet': pet})

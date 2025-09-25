from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),                                      # 🏠 Home Page
    path('pets/', views.pets, name='pets'),                                 # 🐾 Pet Listing with Search/Filter
    path('pets/<int:pet_id>/', views.pet_detail, name='pet_detail'),        # 🔍 View Individual Pet
    path('history/', views.adoption_history, name='adoption_history'),      # 📜 Adoption History
    
    # ❌ Delete Adoption History
    path('history/delete_all/', views.delete_adoption_history, name='delete_adoption_history'),
    path('history/delete/<int:adoption_id>/', views.delete_single_adoption, name='delete_single_adoption'),

    path('pets/<int:pet_id>/toggle/', views.toggle_adoption, name='toggle_adoption'),  # 🔁 Toggle Adopt Status
    path('pets/<int:pet_id>/edit/', views.edit_pet, name='edit_pet'),       # ✏️ Edit Pet (Admin only)
    path('pets/<int:pet_id>/delete/', views.delete_pet, name='delete_pet'), # ❌ Delete Pet (Admin only)
    path('adopt/<int:pet_id>/', views.pet_detail, name='pet_detail'),
    path('payment-success/<int:pet_id>/', views.payment_success, name='payment_success'),
    # ❌ Delete Search History
    path('delete_search_history/', views.delete_search_history, name='delete_search_history'), 
]

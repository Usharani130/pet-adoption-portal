from django.contrib import admin
from .models import Pet, Adoption

# 🐾 Customize Pet Admin
@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ('name', 'species', 'breed', 'age', 'gender', 'is_adopted')
    list_filter = ('species', 'gender', 'is_adopted')
    search_fields = ('name', 'species', 'breed')
    ordering = ('is_adopted', 'species')  # Optional: adopted pets shown last

# 📝 Customize Adoption Admin
@admin.register(Adoption)
class AdoptionAdmin(admin.ModelAdmin):
    list_display = ('adopter_name', 'pet', 'adopter_email', 'adoption_date')
    search_fields = ('adopter_name', 'adopter_email', 'pet__name')
    list_filter = ('adoption_date',)

from django.db import models

# 🐶 Pet Model
class Pet(models.Model):
    name = models.CharField(max_length=100)
    species = models.CharField(max_length=50)  # e.g., Dog, Cat
    breed = models.CharField(max_length=100, blank=True)
    age = models.IntegerField()
    gender = models.CharField(max_length=10)  # e.g., Male, Female
    description = models.TextField(blank=True)
    is_adopted = models.BooleanField(default=False)
    image = models.ImageField(upload_to='pet_images/', blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # ✅ manual fee
    def __str__(self):
        return f"{self.name} ({self.species})"


# 📝 Adoption Model
class Adoption(models.Model):
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    adopter_name = models.CharField(max_length=100)
    adopter_email = models.EmailField()
    adoption_date = models.DateTimeField(auto_now_add=True)  # Automatically records the date/time of adoption

    def __str__(self):
        return f"{self.adopter_name} adopted {self.pet.name} on {self.adoption_date.strftime('%Y-%m-%d')}"

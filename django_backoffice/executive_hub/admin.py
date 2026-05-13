from django.contrib import admin
from .models import CustomUser, ArtisanProduct

admin.site.register(CustomUser)
admin.site.register(ArtisanProduct)

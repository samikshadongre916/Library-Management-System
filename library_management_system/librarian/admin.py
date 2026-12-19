
# admin.py is used to register Django models with the built-in Django Admin Panel.
# It allows authorized staff/admin users to manage database records through a ready-made interface.
#
# After registering a model, we can:
# 1. View existing database records.
# 2. Add new records.
# 3. Update existing records.
# 4. Delete records.
#
# Registering models here does NOT create database tables.
# Database tables are created through models.py and migrations.
#
# Registering models in admin.py is OPTIONAL.
# Our APIs will work even if models are not registered here.
#
# Django Admin is mainly for internal database management.
# It is different from:
# - DRF Browsable API: Used to test API endpoints through the browser.
# - Application Frontend: The actual interface used by application users.
#
# We can register models using:
# admin.site.register(ModelName)



from django.contrib import admin
from librarian.models import LibrarianProfile

admin.site.register(LibrarianProfile)



# UserAdmin provides Django's built-in admin interface for managing our custom User model's authentication and user details
# Important: Registration doesn't create records. It only makes those models available in the Admin Panel.

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from users.models import User

# allowing normal uesr model with customised fields only for anmin pannel
#admin.register(User, UserAdmin)
# successfully created user admin panel so if want to register as librarian use admin panel
# /api/admin/
''' for future improvement : - Separate Staff Admin system.
                            OTP verification.
                            Separate librarian registration API.
                            Extra admin dashboard(superuser)'''


@admin.register(User)
class CustomUserAdmin(UserAdmin):

    fieldsets = UserAdmin.fieldsets + (
        ('Library Role', {'fields': ('role',)}),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Library Role', {'fields': ('role',)}),
    )

    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'email')

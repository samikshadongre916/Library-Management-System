from rest_framework.permissions import BasePermission

# only librarian can access 

class IsLibrarian(BasePermission):

    def has_permission(self, request, view):
        return (
            request.user and
            request.user.is_authenticated and
            request.user.role == 'LIBRARIAN'
        )
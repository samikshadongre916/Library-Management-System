from django.urls import path
from . import views

urlpatterns = [
    path('members/', views.get_all_users, name = 'get_all_users'),

    path('members/<int:user_id>/', views.get_user_by_id, name='get_user_by_id'),

    path('register/', views.register_user, name='register_user'),

    path('members/<int:user_id>/update/', views.update_user, name='update_user'),

    path('members/<int:user_id>/delete/', views.delete_user, name='delete_user'),
]
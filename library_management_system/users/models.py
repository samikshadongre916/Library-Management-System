from django.db import models
from django.contrib.auth.models import AbstractUser         # user authentication (AbstractUser is class)

# define user authentication model
# but we are not making two different auth for u & l so we are here distinguishing the roles of them what they can access

class User(AbstractUser): 
    ROLE_CHOICES = [

        # 'name saved in database', 'name human redale'

        ('USER', 'User'),                       
        ('LIBRARIAN', 'Librarian'),
    ]

    role = models.CharField(
        max_length = 10,
        choices = ROLE_CHOICES,

        # when someone register without defining the role by default it will be user not librarian

        default = 'USER'         
    )

    email = models.EmailField(unique=True)
from django.db import models
from django.conf import settings

class LibrarianProfile(models.Model):

    # Connects one librarian profile to exactly one User account (OneToOneField)

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete = models.PROTECT,
        related_name = 'librarian_profile'
        )

    card_id = models.CharField(
        max_length = 50,
        unique = True
        )

    def __str__(self):
        return self.card_id
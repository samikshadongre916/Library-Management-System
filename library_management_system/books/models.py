from django.db import models
from django.core.validators import MinLengthValidator, RegexValidator

# from django.conf means django's projects folder import settings means import settings.py so we can use AUTH_USER_MODEL 

from django.conf import settings


# author model

class Author(models.Model):

    # give id only when name is unique 

    name = models.CharField(max_length = 200, unique = True, validators = [MinLengthValidator(2)])

    # adding exttra commands to default save() of django
    # telling django to save this name which is striped and lover cased by super()
    
    def save(self, *arg, **kwargs):
        self.name = self.name.strip().lower()
        super().save(*arg, **kwargs)

    def __str__(self):
        return self.name


# book model the fields that will be in book details 

class Book(models.Model):
    title = models.CharField(max_length = 200)
    author = models.ForeignKey(Author,on_delete = models.PROTECT,related_name='books')
    isbn = isbn = models.CharField(
    max_length=13,
    unique=True,
    validators=[
        MinLengthValidator(13),
        RegexValidator(
            regex=r'^\d{13}$',
            message='ISBN must contain exactly 13 digits.'
        )
    ]
)
    published_year = models.PositiveIntegerField()
    category = models.CharField(max_length = 100)
    total_copies = models.PositiveIntegerField(default = 1)

    def save(self, *arg, **kwargs):
        self.title = self.title.strip().lower()
        self.category = self.category.strip().lower()
        super().save(*arg, **kwargs)


    # @property : It allows us to access a method like an attribute

    @property
    def available_copies(self):
        borrowed = self.borrow_records.filter(status='BORROWED').count()

        return self.total_copies - borrowed

    def __str__(self):
        return self.title


# model for book records (Borrow \ Return)

class BorrowRecord(models.Model):

    STATUS_CHOICES = [
        ('BORROWED', 'Borrowed'),
        ('RETURNED', 'Returned'),
    ]

    # every borrowing record is associated with one user (Foreignkey)
    # Django needs to know which User model our project uses
    # this user is refering to the model of that perticuler user by settings.AUTH_USER_MODEL
    # and using foregn key its making and retionship inn database between this user and other fields in this model

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='borrow_records'
    )

    # Similarly, the book field connects the borrowing record to one book (Foreignkey)

    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name='borrow_records'
    )

    # Django automatically records the date when the borrowing record is first created (auto_now_add=True)

    borrow_date = models.DateField(auto_now_add=True)

    due_date = models.DateField()

    # When a book is borrowed, it hasn't been returned yet.
    # Therefore, return_date can remain empty.
    # null=True: Database allows NULL.
    # blank=True: Django validation allows an empty value

    return_date = models.DateField(
        null=True,
        blank=True
    )

    # It tells us whether a borrowing transaction is active or completed

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='BORROWED'
    )
    
# payment history

class PaymentRecord(models.Model):
    borrow_record = models.OneToOneField(
        BorrowRecord,
        on_delete=models.PROTECT,
        related_name='payment_record'
    )

    amount = models.PositiveIntegerField()

    collected_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='collected_library_payments'
    )

    paid_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment of {self.amount} for {self.borrow_record}"
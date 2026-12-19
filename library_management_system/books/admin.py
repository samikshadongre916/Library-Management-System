from django.contrib import admin
from books.models import Book, BorrowRecord, Author
# Django Admin gives us an interface to inspect and manage database records without building a frontend
# Register your models here.

# This tells Django Admin to make both models available in its management interface

admin.site.register(Author)
admin.site.register(Book)
admin.site.register(BorrowRecord)
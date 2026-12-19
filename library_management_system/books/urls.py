from django.urls import path
# import all functions from same app complete views.py
from . import views 

urlpatterns = [
    path('books/', views.get_all_books, name = 'get_all_books'),

    # It tells Django to capture the integer from the URL and pass it to our view
    # get book details by ID 

    path('books/<int:book_id>/', views.get_book_details, name = 'get_book_details'),

    # create book

    path('books/create/', views.create_book, name = 'create_book'),

    # update or delete book

    path('books/<int:book_id>/change/', views.change_book, name = 'change_book'),

    # borrow book by user

    path('borrowrecords/<int:book_id>/borrow/', views.borrow_book, name = 'borrow_book'),

    # borrow book by librarian

    path('librarian/borrow/',views.librarian_borrow_book,name='librarian_borrow_book'),

    # borrow borrow + return books history (current + past)

    path('my/borrowhistory/', views.my_borrowing_history, name='my_borrowing_history'),
    # 1 step
    # check return data 

    path('borrowrecords/check-return/',views.check_return,name='check_return'),

    # payment check

    path('payment/confirm/',views.confirm_payment,name='confirm_payment'),

    # 2 step
    # return book
    # ID  from request bodt not url

    path('borrowrecords/return/', views.return_book, name = 'return_book'),

    # library report

    path('reports/', views.library_reports, name='library_reports'),
]
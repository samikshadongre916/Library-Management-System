# serializer controls which model fields are converted into API response data and how they are represented
# serializers help to validate the data which is sended or recieved from API to backend 
# such as from request API => JSON -> python / django data -> database objects
# also as to responce API => python -> JSON / database objects -> django data
from rest_framework import serializers
from .models import Book, BorrowRecord, Author, PaymentRecord

# ModelSerializer is a built-in DRF class
# It automatically creates serializer fields based on our Django model

class BookSerializers(serializers.ModelSerializer):
    # outside Meta : This is a field declaration
    author_name = serializers.CharField(write_only = True)
    # this name came from author model  in string format from __str__ function 
    author = serializers.StringRelatedField(read_only = True)
    available_copies = serializers.ReadOnlyField()

    # This is an inner configuration class. It tells the serializer how to work with our model

    class Meta:
        # Meta  : Which model should this serializer work with, and which fields should be included in its output?

        # Tells the serializer which model it should handle

        model = Book

        # tell to serialize all fields in models includin automatically generated ID and author name came from author model in string 
 
        fields = ['id', 
                  'title', 
                  'author', 
                  'author_name',
                  'isbn',
                  'category',
                  'published_year',
                  'total_copies',
                  'available_copies'
                  ]

        read_only_fields = ['id']

    # when request came urls match go to views it will ge to serializer validate send to book model to create book 
    # but book model want author object which came after creating author entry in data base
    # so it again come to serializer it has this create function it has validet data which is validate from request json data 
    # validate data is in python dictionary form now we dont want author_name we want auther object so we pop author_name from validated data not actual json request
    # but it still in function author_ name variable because it pop not delete 
    # now author is  variable  now create is object by going to author model by get or create its checking name = authtor means the author name which is now strip and lower
    # if found give object only if not found create entry and give object to author variable
    # it will gve and create book by book model and create book and put to book variable with asigning author (variable in book model ) to author (object created now )

    def create(self, validated_data):
        author_name = validated_data.pop('author_name')

        author, created = Author.objects.get_or_create(
            name=author_name.strip().lower()
            )

        book = Book.objects.create(
            author=author,
            **validated_data
        )

        return book


    # update existing data

    def update(self, instance, validated_data):

        author_name = validated_data.pop('author_name', None)
        # instead of throwing error return none if author name not  send 
        if author_name is not None:
            author, created = Author.objects.get_or_create(
                name=author_name.strip().lower()
            )
            instance.author = author

        # setattr() changes the value inside the Python object in memory.

        for field, value in validated_data.items():
            setattr(instance, field, value)

        instance.save()

        return instance


class BorrowRecord_Serializer(serializers.ModelSerializer):
    class Meta:
        model = BorrowRecord
        fields = '__all__'

        # this "user" variable is in books -> models.py -> BorrowRecord model
        # the data which cannot modify here while borrowing
        # here this "user" reference is telling that the person who log in and his dashboard showing borrow button so the 
        # the login person without entering his details again because he is logged in he can borrow book with his reference login details 
        # thats why its only redable and even frontend will not have any feature to add just borrow button when login

        read_only_fields = [
            'user',
            'book',
            'borrow_date',
            'due_date',
            'return_date',
            'status'
        ]


class PaginatedBookSerializer(serializers.Serializer):
    count = serializers.IntegerField()
    next = serializers.URLField(allow_null=True)
    previous = serializers.URLField(allow_null=True)
    results = BookSerializers(many=True)

#  my borrowed boo record 
# need book title to show which book is borrowed

class MyBorrowedBooksSerializer(serializers.ModelSerializer):
    book_title = serializers.CharField(
        source='book.title',
        read_only=True
    )

    class Meta:
        model = BorrowRecord
        fields = [
            'id',
            'book',
            'book_title',
            'borrow_date',
            'due_date',
            'return_date',
            'status'
        ]





class LibraryReportSerializer(serializers.Serializer):

    total_book_titles = serializers.IntegerField()
    total_book_copies = serializers.IntegerField()
    total_members = serializers.IntegerField()
    currently_borrowed = serializers.IntegerField()
    returned_records = serializers.IntegerField()
    overdue_books = serializers.IntegerField()

class LibrarianBorrowRequestSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    book_id = serializers.IntegerField()


class ReturnCheckRequestSerializer(serializers.Serializer):
    user_id = serializers.IntegerField()
    book_id = serializers.IntegerField()

# responce only not model use

class ReturnCheckSerializer(serializers.Serializer):

    user_id = serializers.IntegerField()
    book_id = serializers.IntegerField()
    borrow_date = serializers.DateField()
    due_date = serializers.DateField()
    overdue_days = serializers.IntegerField()
    late_fee = serializers.IntegerField()
    payment_required = serializers.BooleanField()

class PaymentRequestSerializer(ReturnCheckSerializer):
    pass


class PaymentResponseSerializer(ReturnCheckSerializer):
    payment_record_id = serializers.IntegerField()
    payment_amount = serializers.IntegerField()
    collected_by = serializers.IntegerField()
    paid_at = serializers.DateTimeField()


class ReturnBookRequestSerializer(ReturnCheckSerializer):
    payment_record_id = serializers.IntegerField(required=False)


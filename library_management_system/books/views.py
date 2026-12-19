from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Book, BorrowRecord, PaymentRecord
from .serializers import (
    BookSerializers,
    BorrowRecord_Serializer,
    MyBorrowedBooksSerializer,
    ReturnCheckSerializer,
    LibraryReportSerializer,
    LibrarianBorrowRequestSerializer,
    ReturnCheckRequestSerializer,
    ReturnBookRequestSerializer,
    PaginatedBookSerializer,
    PaymentResponseSerializer,
    PaymentRequestSerializer
)
from django.shortcuts import get_object_or_404
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q, Count, F, Sum
from .pagination import BookPagination
from users.permissions import IsLibrarian
from django.contrib.auth import get_user_model
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse


# get all books
# also books by searching all match books if query parameter passed in url
# filters
@extend_schema(
    tags=['Books'],
    parameters=[
        OpenApiParameter(
            name='search',
            type=str,
            location=OpenApiParameter.QUERY,
            description='Search by book ID, title, author, ISBN or category.'
        ),
        OpenApiParameter(
            name='category',
            type=str,
            location=OpenApiParameter.QUERY,
            description='Filter books by category.'
        ),
        OpenApiParameter(
            name='author',
            type=str,
            location=OpenApiParameter.QUERY,
            description='Filter books by author name.'
        ),
        OpenApiParameter(
            name='published_year',
            type=int,
            location=OpenApiParameter.QUERY,
            description='Filter books by publication year.'
        ),
        OpenApiParameter(
            name='available_only',
            type=bool,
            location=OpenApiParameter.QUERY,
            description='Show only books that are available.'
        )
    ],
    responses={
        200: PaginatedBookSerializer,
        400: OpenApiResponse(description='Invalid query parameters.')
    }
)

@api_view(['GET'])
def get_all_books(request):
    search_filter = Q()

    search_value = request.query_params.get('search')

    category = request.query_params.get('category')
    author = request.query_params.get('author')
    published_year = request.query_params.get('published_year')
    available_only = request.query_params.get('available_only')

    if search_value:

        search_filter = (
            Q(title__icontains=search_value) |
            Q(author__name__icontains=search_value) |
            Q(isbn__icontains=search_value) |
            Q(category__icontains=search_value)
        )

        if search_value.isdigit():
            search_filter |= Q(id=int(search_value))

        books = Book.objects.filter(search_filter)
        if search_value and not books.exists():
            return Response(
        {'message': 'No books found matching your search.'},
        status=200
    )

    else:
        books = Book.objects.all()
    #  author → ForeignKey field in the Book model.
    #  __ → Follow the relationship.
    #  name → Field inside the Author model.
    #  __iexact → Compare the complete name, ignoring uppercase/lowercase differences
    #  exact → Exact matching, case-sensitive (for text fields).
    #  iexact → Exact matching, case-insensitive (for text fields).
    #  published_year → An integer field, so uppercase/lowercase doesn't apply

    if category:
        books = books.filter(category__iexact=category)
    if author:
        books = books.filter(author__name__iexact=author)
    if published_year:
        books = books.filter(published_year=published_year)

    # availability filter
    # cant directly use because availability is not a datafield it property of python

    if available_only == 'true':

        books = books.annotate(
            borrowed_count=Count(
                'borrow_records',
                filter=Q(borrow_records__status='BORROWED')
            )
        )

        books = books.filter(
            total_copies__gt=F('borrowed_count')
        )
        

    #  BookPagination() creates an object of our pagination class.
    #  paginate_queryset(books, request) divides the filtered books into pages according to the requested page number.
    #  BookSerializers(page, many=True) converts only the books on the current page into response data.
    #  get_paginated_response() returns the data along with pagination information.

    paginator = BookPagination()
    page = paginator.paginate_queryset(books, request)

    serializer = BookSerializers(page, many=True)

    return paginator.get_paginated_response(serializer.data)


@extend_schema(
    tags=['Books'],
    responses={
        200: BookSerializers,
        404: OpenApiResponse(description='Book not found.')
    }
)
@api_view(['GET'])
def get_book_details(request, book_id):

    try:
        book = Book.objects.get(id=book_id)
    except Book.DoesNotExist:
        return Response(
            {'error': 'Book does not exist.'},
            status=404
        )

    serializer = BookSerializers(book)

    return Response(serializer.data, status=200)


# create book
@extend_schema(
    tags=['Books'],
    request=BookSerializers,
    responses={201: BookSerializers}
)

@api_view(['POST'])
@permission_classes([IsLibrarian])
def create_book(request):
    serializer = BookSerializers(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


# update and delete
@extend_schema(
    tags=['Books'],
    request=BookSerializers,
    responses={200: BookSerializers}
)
@api_view(['PUT', 'PATCH', 'DELETE'])
@permission_classes([IsLibrarian])
def change_book(request, book_id):

    book = get_object_or_404(Book, id=book_id)
    # PUT: Update complete book data
    if request.method == 'PUT':

        serializer = BookSerializers(
            instance=book,
            data=request.data
        )

    # PATCH: Update only submitted fields
    elif request.method == 'PATCH':

        serializer = BookSerializers(
            instance=book,
            data=request.data,
            partial=True
        )

    # delete
    elif request.method == 'DELETE':
        book.delete()
        return Response(
            {"message": "Book deleted successfully"},
            status=status.HTTP_200_OK
        )

    # Validate and save updated data
    if serializer.is_valid():

        updated_book = serializer.save()

        response_serializer = BookSerializers(updated_book)

        return Response(response_serializer.data)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )

# Borrow book
# borrow book only by user who is login and not have borrweed same book currently
# Because borrowing a book creates a new record in our database. We are not merely reading or displaying existing information

@extend_schema(
    tags=['Borrow'],
    request=None,
    responses={201: BorrowRecord_Serializer}
)
@api_view(['POST'])

# It checks whether the request comes from an authenticated user

@permission_classes([IsAuthenticated])

# take book id from request 

def borrow_book(request, book_id):

    # is book of this id exist ? if not raise 404 error instead of crashing

    book = get_object_or_404(Book, id=book_id)

    # is user has already borrowed same book and not returned yet?
    # request.user : the same user who request for borrow whos details match with his login details 
    # .exists()  :  This checks whether at least one matching record exists.

    already_borrowed = BorrowRecord.objects.filter(
        user=request.user,
        book=book,
        status='BORROWED'
    ).exists()

    if already_borrowed:
        return Response(
            {"error": "You have already borrowed this book"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if book.available_copies <= 0:
        return Response(
            {"error": "No copies available"},
            status=status.HTTP_400_BAD_REQUEST
        )


    # this user and book are the fields of BorrowRecord model who are actually the references of that 
    # that user and book who are borrowing book and refence is their models
    # and right side book and request.user are this user who request for borrow and the book to borrow 
    # book = get_object_or_404(Book, id=book_id)
    # In short  :  because borrowing book go to borrowrecord model fill fields fromm request.user and 
    # the field who has relationship with who is borowing and which boo put this user and books reference their 

    borrow_record = BorrowRecord.objects.create(
        user=request.user,
        book=book,
        due_date=timezone.localdate() + timedelta(days=14)
    )

    serializer = BorrowRecord_Serializer(borrow_record)

    return Response(
        serializer.data,
        status=status.HTTP_201_CREATED
    )


# borrow by librarian

@extend_schema(
    tags=['Borrow'],
    request=LibrarianBorrowRequestSerializer,
    responses={201: BorrowRecord_Serializer}
)
@api_view(['POST'])
@permission_classes([IsLibrarian])
def librarian_borrow_book(request):

    # Step 1: Validate request body
    serializer = LibrarianBorrowRequestSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    # Step 2: Get both IDs
    user_id = serializer.validated_data['user_id']
    book_id = serializer.validated_data['book_id']

    # Step 3: Find the selected member
    User = get_user_model()
    member = get_object_or_404(User, id=user_id, role='USER')

    # Step 4: Find the selected book
    book = get_object_or_404(Book, id=book_id)

    # Step 5: Prevent duplicate borrowing
    already_borrowed = BorrowRecord.objects.filter(
        user=member,
        book=book,
        status='BORROWED'
    ).exists()

    if already_borrowed:
        return Response(
            {'error': 'This member has already borrowed this book.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Step 6: Check book availability
    if book.available_copies <= 0:
        return Response(
            {'error': 'This book is currently unavailable.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Step 7: Create borrowing record for the selected member
    borrow_record = BorrowRecord.objects.create(
        user=member,
        book=book,
        due_date=timezone.localdate() + timedelta(days=14)
    )

    # Step 8: Return successful response
    response_serializer = BorrowRecord_Serializer(borrow_record)

    return Response(
        response_serializer.data,
        status=status.HTTP_201_CREATED
    )



# check is book is borrowed for return process
@extend_schema(tags=['Return'],request=ReturnCheckRequestSerializer,responses={200: ReturnCheckSerializer})

@api_view(['POST'])
@permission_classes([IsLibrarian])
def check_return(request):

    # Step 1: Validate request body
    serializer = ReturnCheckRequestSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    user_id = serializer.validated_data['user_id']
    book_id = serializer.validated_data['book_id']

    if not user_id or not book_id:
        return Response(
            {'error': 'User ID and Book ID are required.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    borrow_record = BorrowRecord.objects.filter(
        user_id=user_id,
        book_id=book_id,
        status='BORROWED'
    ).first()

    if not borrow_record:
        return Response(
            {'error': 'No active borrowing record found for this user and book.'},
            status=status.HTTP_404_NOT_FOUND
        )
    # timezone.localdate() gets today's date using Django's timezone settings.
    # borrow_record.due_date gets the due date from the database.
    # today - borrow_record.due_date calculates the difference between the dates.
    # .days extracts the number of days.
    # max(..., 0) ensures overdue days never become negative.

    today = timezone.localdate()

    overdue_days = max(
        (today - borrow_record.due_date).days,
        0
    )

    late_fee_per_day = 5

    late_fee = overdue_days * late_fee_per_day

    response_data = {
    'user_id': borrow_record.user_id,
    'book_id': borrow_record.book_id,
    'borrow_date': borrow_record.borrow_date,
    'due_date': borrow_record.due_date,
    'overdue_days': overdue_days,
    'late_fee': late_fee,
    'payment_required': late_fee > 0
    }

    serializer = ReturnCheckSerializer(data=response_data)
    serializer.is_valid(raise_exception=True)

    return Response(serializer.data)

# payment
@extend_schema(tags=['Payment'],request=PaymentRequestSerializer,responses={200: ReturnCheckSerializer, 201: PaymentResponseSerializer})
@api_view(['POST'])
@permission_classes([IsLibrarian])
def confirm_payment(request):

    serializer = PaymentRequestSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    data = serializer.validated_data

    user_id = data['user_id']
    book_id = data['book_id']

    # Find the active borrowing record
    borrow_record = BorrowRecord.objects.filter(
        user_id=user_id,
        book_id=book_id,
        status='BORROWED'
    ).first()

    if not borrow_record:
        return Response(
            {'error': 'Active borrowing record not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

    # Recalculate fee using database data
    today = timezone.localdate()

    overdue_days = max(
        (today - borrow_record.due_date).days,
        0
    )

    late_fee = overdue_days * 5

    # Verify Check Return response
    if (
        data['overdue_days'] != overdue_days
        or data['late_fee'] != late_fee
        or data['payment_required'] != (late_fee > 0)
    ):
        return Response(
            {'error': 'Return calculation has changed. Please check return again.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # If payment is not required, skip payment
    if data['payment_required'] is False:
        return Response(
            ReturnCheckSerializer(data).data,
            status=status.HTTP_200_OK
        )

    # Prevent duplicate payment
    if PaymentRecord.objects.filter(
        borrow_record=borrow_record
    ).exists():
        return Response(
            {'error': 'Payment has already been recorded.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # Save payment collected by logged-in librarian
    payment = PaymentRecord.objects.create(
        borrow_record=borrow_record,
        amount=late_fee,
        collected_by=request.user
    )

    # Send payment response
    response_data = {
        **data,
        'payment_record_id': payment.id,
        'payment_amount': payment.amount,
        'collected_by': payment.collected_by_id,
        'paid_at': payment.paid_at
    }

    return Response(
        PaymentResponseSerializer(response_data).data,
        status=status.HTTP_201_CREATED
    )

 
# Return book
@extend_schema(tags=['Return'],request=ReturnBookRequestSerializer,responses={200: BorrowRecord_Serializer})
@api_view(['POST'])
@permission_classes([IsLibrarian])
def return_book(request):

    serializer = ReturnBookRequestSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    user_id = serializer.validated_data['user_id']
    book_id = serializer.validated_data['book_id']

    borrow_record = BorrowRecord.objects.filter(
        user_id=user_id,
        book_id=book_id,
        status='BORROWED'
    ).first()

    if borrow_record is None:
        return Response(
            {'error': 'Active borrowing record not found.'},
            status=status.HTTP_404_NOT_FOUND
        )

    today = timezone.localdate()

    overdue_days = max(
        (today - borrow_record.due_date).days,
        0
    )

    late_fee = overdue_days * 5

    if (
        serializer.validated_data['overdue_days'] != overdue_days
        or serializer.validated_data['late_fee'] != late_fee
        or serializer.validated_data['payment_required'] != (late_fee > 0)
        ):
        return Response(
            {'error': 'Return calculation has changed. Please check return again.'},
            status=status.HTTP_400_BAD_REQUEST
        )

    # If late fee exists, verify actual saved payment
    if late_fee > 0:

        payment_record_id = serializer.validated_data.get(
            'payment_record_id'
        )

        payment = PaymentRecord.objects.filter(
            id=payment_record_id,
            borrow_record=borrow_record,
            amount=late_fee
        ).first()

        if payment is None:
            return Response(
                {'error': 'Payment not recorded. Book cannot be returned.'},
                status=status.HTTP_400_BAD_REQUEST
            )

    # Return book
    borrow_record.status = 'RETURNED'
    borrow_record.return_date = today
    borrow_record.save()

    response_serializer = BorrowRecord_Serializer(borrow_record)

    return Response(
        response_serializer.data,
        status=status.HTTP_200_OK
    )


# boorowed and return book history records of specific user 
# it can fetch borrowed and returned both data of login user 
@extend_schema(tags=['MyBorrowHistory'])
@api_view(['GET'])
@permission_classes([IsAuthenticated])
def my_borrowing_history(request):
    borrow_records = BorrowRecord.objects.filter(
        user=request.user,
    ).order_by('-borrow_date')

    serializer = MyBorrowedBooksSerializer(
        borrow_records,
        many=True
    )

    return Response(serializer.data)

# library record
@extend_schema(tags=['Reports'])
@api_view(['GET'])
@permission_classes([IsLibrarian])
def library_reports(request):

    User = get_user_model()

    total_books = Book.objects.count()

    total_copies = Book.objects.aggregate(
        total=Sum('total_copies')
    )['total'] or 0

    total_members = User.objects.filter(role='USER').count()

    currently_borrowed = BorrowRecord.objects.filter(
        status='BORROWED'
    ).count()

    returned_books = BorrowRecord.objects.filter(
        status='RETURNED'
    ).count()

    overdue_books = BorrowRecord.objects.filter(
        status='BORROWED',
        due_date__lt=timezone.localdate()
    ).count()

    report_data = {
        'total_book_titles': total_books,
        'total_book_copies': total_copies,
        'total_members': total_members,
        'currently_borrowed': currently_borrowed,
        'returned_records': returned_books,
        'overdue_books': overdue_books
    }

    serializer = LibraryReportSerializer(data=report_data)
    serializer.is_valid(raise_exception=True)

    return Response(
        serializer.data,
        status=status.HTTP_200_OK
    )
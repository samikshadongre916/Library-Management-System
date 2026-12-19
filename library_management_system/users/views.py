from .models import User
from rest_framework.decorators import api_view, permission_classes
from users.permissions import IsLibrarian
from .paginations import MemberPagination
from rest_framework.response import Response
from .serializers import User_Serializer, PaginatedMemberSerializer, RegisterSerializer, UpdateMemberSerializer
from django.db.models import Q
from drf_spectacular.utils import extend_schema, OpenApiParameter, OpenApiResponse

@extend_schema(
    tags=['Members'],
    parameters=[
        OpenApiParameter(
            name='search',
            type=str,
            location=OpenApiParameter.QUERY,
            description='Search by member ID, username, first name, last name or email.'
        ),
        OpenApiParameter(
            name='is_active',
            type=bool,
            location=OpenApiParameter.QUERY,
            description='Filter members by active status (true or false).'
        ),
    ],
    responses={
        200: PaginatedMemberSerializer,
        400: OpenApiResponse(description='Invalid query parameters.')
    }
)
@api_view(['GET'])
@permission_classes([IsLibrarian])
def get_all_users(request):

    # Get only normal USER-role members
    members = User.objects.filter(role='USER')

    # Get search query
    search_value = request.query_params.get('search', '').strip()

    # Get active filter
    is_active = request.query_params.get('is_active')

    # SEARCH
    if search_value:
        search_filter = (
            Q(username__icontains=search_value) |
            Q(first_name__icontains=search_value) |
            Q(last_name__icontains=search_value) |
            Q(email__icontains=search_value)
        )

        # Also search by member ID if input is numeric
        if search_value.isdigit():
            search_filter |= Q(id=int(search_value))

        members = members.filter(search_filter)
        if search_value and not members.exists():
            return Response(
        {'message': 'No members found matching your search.'},
        status=200
    )

    # ACTIVE / INACTIVE FILTER
    if is_active is not None:
        is_active = is_active.lower()

        if is_active not in ['true', 'false']:
            return Response(
                {'error': "is_active must be either 'true' or 'false'."},
                status=400
            )

        members = members.filter(is_active=(is_active == 'true'))

    # ORDERING (important for consistent pagination)
    members = members.order_by('id')

    # PAGINATION
    paginator = MemberPagination()
    page = paginator.paginate_queryset(members, request)

    serializer = User_Serializer(page, many=True)

    return paginator.get_paginated_response(serializer.data)



@extend_schema(
    tags=['Members'],
    responses={
        200: User_Serializer,
        404: OpenApiResponse(description='Member not found.')
    }
)
@api_view(['GET'])
@permission_classes([IsLibrarian])
def get_user_by_id(request, user_id):

    try:
        member = User.objects.get(id=user_id, role='USER')
    except User.DoesNotExist:
        return Response(
            {'error': 'Member does not exist.'},
            status=404
        )

    serializer = User_Serializer(member)

    return Response(serializer.data, status=200)

# permission_classes([]) allows a person who isn't logged in to register
@extend_schema(
    tags=['Authentication'],
    request=RegisterSerializer,
    responses={
        201: OpenApiResponse(
            description='Account created successfully.'
        ),
        400: OpenApiResponse(
            description='Invalid registration data or duplicate username/email.'
        )
    }
)
@api_view(['POST'])
@permission_classes([])
def register_user(request):

    serializer = RegisterSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()

        return Response(
            {'message': 'Account created successfully.'},
            status=201
        )

    return Response(serializer.errors, status=400)


@extend_schema(
    tags=['Members'],
    request=UpdateMemberSerializer,
    responses={
        200: UpdateMemberSerializer,
        400: OpenApiResponse(description='Invalid member data.'),
        404: OpenApiResponse(description='Member not found.')
    }
)
@api_view(['PUT', 'PATCH'])
@permission_classes([IsLibrarian])
def update_user(request, user_id):

    try:
        member = User.objects.get(id=user_id, role='USER')
    except User.DoesNotExist:
        return Response(
            {'error': 'Member does not exist.'},
            status=404
        )

    serializer = UpdateMemberSerializer(
        member,
        data=request.data,
        partial=(request.method == 'PATCH')
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=200)

    return Response(serializer.errors, status=400)


@extend_schema(
    tags=['Members'],
    responses={
        200: OpenApiResponse(description='Member deleted successfully.'),
        400: OpenApiResponse(description='Member cannot be deleted because borrowing records exist.'),
        404: OpenApiResponse(description='Member not found.')
    }
)
@api_view(['DELETE'])
@permission_classes([IsLibrarian])
def delete_user(request, user_id):

    try:
        member = User.objects.get(id=user_id, role='USER')
    except User.DoesNotExist:
        return Response(
            {'error': 'Member does not exist.'},
            status=404
        )

    from django.db.models import ProtectedError

    try:
        member.delete()
    except ProtectedError:
        return Response(
            {'error': 'Cannot delete member because borrowing records exist.'},
            status=400
        )

    return Response(
        {'message': 'Member deleted successfully.'},
        status=200
    )
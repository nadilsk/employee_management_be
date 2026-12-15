
from rest_framework import status
from django.contrib.auth import authenticate
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from .serializers import(
 UserSignupSerializer, UserLoginSerializer, UserLogoutSerializer, 
 EmployeeSerializer
)
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.exceptions import TokenError
from . models import Employee
from django.shortcuts import get_object_or_404
from . pagination import EmployeePagination
from django.db.models import Q


@api_view(["POST"])
@permission_classes([AllowAny])
def user_signup(request):
    serializer = UserSignupSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["POST"])
@permission_classes([AllowAny])
def user_login(request):
    serializer = UserLoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    email = serializer.validated_data["email"].lower()
    password = serializer.validated_data["password"]

    user = authenticate(username=email, password=password)

    if user is None:
        return Response(
            {"detail": "Invalid email or password."},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    refresh = RefreshToken.for_user(user)
    return Response(
        {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": {
                "id": user.id,
                "email": user.email,
            },
        },
        status=status.HTTP_200_OK,
    )

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def user_logout(request):
    serializer = UserLogoutSerializer(data=request.data)
    if serializer.is_valid():
        serializer.save()
        return Response(
            {"detail": "Successfully logged out."},
            status=status.HTTP_205_RESET_CONTENT,
        )
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def employee_list_create(request):
    if request.method == "GET":
        employees = Employee.objects.all().order_by("-id")

        search = request.query_params.get("search")
        if search:
            employees = employees.filter(
                Q(employee_id__icontains=search)
                | Q(full_name__icontains=search)
                | Q(email__icontains=search)
                | Q(phone__icontains=search)
                | Q(department__icontains=search)
                | Q(designation__icontains=search)
                | Q(status__icontains=search)
                )

            department = request.query_params.get("department")
            if department:
                employees = employees.filter(department__iexact=department)

            designation = request.query_params.get("designation")
            if designation:
                employees = employees.filter(designation__iexact=designation)

            emp_status = request.query_params.get("status")
            if emp_status:
                employees = employees.filter(status__iexact=emp_status)

            min_salary = request.query_params.get("min_salary")
            if min_salary:
                employees = employees.filter(salary__gte=min_salary)

            max_salary = request.query_params.get("max_salary")
            if max_salary:
                employees = employees.filter(salary__lte=max_salary)

            joining_date = request.query_params.get("date_of_joining")
            if joining_date:
                employees = employees.filter(date_of_joining=joining_date)

            joined_after = request.query_params.get("joined_after")
            if joined_after:
                employees = employees.filter(date_of_joining__gte=joined_after)

            joined_before = request.query_params.get("joined_before")
            if joined_before:
                employees = employees.filter(date_of_joining__lte=joined_before)

        paginator = EmployeePagination()
        paginated_employees = paginator.paginate_queryset(employees, request)
        serializer = EmployeeSerializer(paginated_employees, many=True)
        return paginator.get_paginated_response(serializer.data)

    elif request.method == "POST":
        serializer = EmployeeSerializer(data=request.data, context={"request": request})
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(["GET", "PUT", "PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def employee_view_update(request, id):
    employee = get_object_or_404(Employee, pk=id)

    if request.method == "GET":
        serializer = EmployeeSerializer(employee)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method in ["PUT", "PATCH"]:
        partial = request.method == "PATCH"
        serializer = EmployeeSerializer(employee, data=request.data, partial=partial)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "DELETE":
        employee.delete()
        return Response(
            {"detail": "Employee deleted successfully."},
            status=status.HTTP_204_NO_CONTENT,
        )
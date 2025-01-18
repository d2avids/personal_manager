from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from finances.services.aggregated_transactions import AggregatedTransactionsService


@api_view(['GET'])
def get_aggregated_income(request):
    service = AggregatedTransactionsService(
        True,
        request.user.id,
        currency=request.GET.get('currency', 'USD'),
        group_by=request.GET.get('groupBy', 'quarter'),
        start_date=request.GET.get('startDate'),
        end_date=request.GET.get('endDate'),
    )
    labels, data = service.get()
    data = data
    return Response({
        "labels": labels,
        "data": data,
        "total": sum(data),
        "currency": 'USD',
        "currency_symbol": '$',
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_aggregated_expense(request):
    service = AggregatedTransactionsService(
        False,
        request.user.id,
        currency=request.GET.get('currency', 'USD'),
        group_by=request.GET.get('groupBy', 'quarter'),
        start_date=request.GET.get('startDate'),
        end_date=request.GET.get('endDate'),
    )
    labels, data = service.get()
    data = data
    return Response({
        "labels": labels,
        "data": data,
        "total": sum(data),
        "currency": 'USD',
        "currency_symbol": '$',
    }, status=status.HTTP_200_OK)


@api_view(['GET'])
def get_projects_by_income(request):
    return Response({
        "labels": ["Project A", "Project B", "Project C", "Project D", "Project 10", "Project 20", "Project 30", "Project 40", "Project 50"],
        "data": [5000, 3000, 7000, 2000, 30000, 15000, 2000, 2500, 3500],
        "currency_symbol": "$"
    })


@api_view(['GET'])
def get_projects_by_expenses(request):
    return Response({
        "labels": ["Project A", "Project B", "Project C", "Project D", "Project 10", "Project 20", "Project 30", "Project 40", "Project 50"],
        "data": [5000, 3000, 7000, 2000, 30000, 15000, 2000, 2500, 3500],
        "currency_symbol": "$"
    })


@api_view(['GET'])
def get_categories_by_income(request):
    return Response({
        "labels": ["Category A", "Category B", "Category C", "Category D", "Salary", "Tutoring", "Something", 'emmm'],
        "data": [5000, 3000, 7000, 2000, 30000, 15000, 2000, 5000],
        "currency_symbol": "$"
    })


@api_view(['GET'])
def get_categories_by_expenses(request):
    return Response({
        "labels": ["Category A", "Category B", "Category C", "Category D", "Salary", "Tutoring", "Something", 'emmm'],
        "data": [5000, 3000, 7000, 2000, 30000, 15000, 2000, 5000],
        "currency_symbol": "$"
    })

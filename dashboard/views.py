from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from history.models import PredictionHistory
from finance.models import LoanPrediction, CreditCardPrediction
from health.models import DiabetesPrediction, HeartDiseasePrediction
from education.models import PlacementPrediction, CareerRecommendation


@login_required
def dashboard_view(request):
    user = request.user

    history_paginator = Paginator(
        PredictionHistory.objects.filter(user=user),
        4,
    )
    history_page = history_paginator.get_page(request.GET.get('history_page'))

    # Return partial template for AJAX requests to optimize performance
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == 'true':
        return render(request, 'dashboard/history_partial.html', {
            'history_page': history_page,
        })

    # Total counts (only executed on initial full page load)
    finance_count = (
        LoanPrediction.objects.filter(user=user).count() +
        CreditCardPrediction.objects.filter(user=user).count()
    )
    health_count = (
        DiabetesPrediction.objects.filter(user=user).count() +
        HeartDiseasePrediction.objects.filter(user=user).count()
    )
    education_count = (
        PlacementPrediction.objects.filter(user=user).count() +
        CareerRecommendation.objects.filter(user=user).count()
    )
    total_count = finance_count + health_count + education_count

    context = {
        'total_count': total_count,
        'finance_count': finance_count,
        'health_count': health_count,
        'education_count': education_count,
        'history_page': history_page,
    }
    return render(request, 'dashboard/dashboard.html', context)

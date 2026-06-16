from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import LoanPredictionForm, CreditCardPredictionForm
from .utils import predict_loan, predict_credit_card
from history.services import create_prediction_history
from prediction_hub.recommendations import get_recommendations


@login_required
def loan_prediction_view(request):
    if request.method == 'POST':
        form = LoanPredictionForm(request.POST)
        if form.is_valid():
            prediction = form.save(commit=False)
            prediction.user = request.user

            # Get prediction
            data = form.cleaned_data
            result = predict_loan(data)

            prediction.prediction_result = result['result']
            prediction.approval_probability = result['probability']
            prediction.eligibility_score = result['score']
            recommendations = get_recommendations(
                'Loan Approval',
                result['result'],
                result['probability'],
            )
            prediction.recommendation = '\n'.join(recommendations)
            prediction.save()

            # Save to history
            create_prediction_history(
                instance=prediction,
                module='Finance',
                prediction_type='Loan Approval',
                prediction_result=result['result'],
            )

            return redirect('finance:loan_result', pk=prediction.pk)
    else:
        form = LoanPredictionForm()

    return render(request, 'finance/loan_prediction.html', {'form': form})


@login_required
def loan_result_view(request, pk):
    prediction = get_object_or_404(request.user.loan_predictions, pk=pk)
    recommendations = get_recommendations(
        'Loan Approval',
        prediction.prediction_result,
        prediction.approval_probability,
    )
    return render(request, 'finance/loan_result.html', {
        'prediction': prediction,
        'recommendations': recommendations,
    })


@login_required
def credit_card_prediction_view(request):
    if request.method == 'POST':
        form = CreditCardPredictionForm(request.POST)
        if form.is_valid():
            prediction = form.save(commit=False)
            prediction.user = request.user

            data = form.cleaned_data
            result = predict_credit_card(data)

            prediction.prediction_result = result['result']
            prediction.credit_risk_score = result['risk_score']
            prediction.approval_percentage = result['approval_percentage']
            prediction.save()

            # Save to history
            create_prediction_history(
                instance=prediction,
                module='Finance',
                prediction_type='Credit Card Approval',
                prediction_result=result['result'],
            )

            return redirect('finance:credit_card_result', pk=prediction.pk)
    else:
        form = CreditCardPredictionForm()

    return render(request, 'finance/credit_card_prediction.html', {'form': form})


@login_required
def credit_card_result_view(request, pk):
    prediction = get_object_or_404(request.user.credit_card_predictions, pk=pk)
    recommendations = get_recommendations(
        'Credit Card Approval',
        prediction.prediction_result,
        prediction.approval_percentage,
    )
    return render(request, 'finance/credit_card_result.html', {
        'prediction': prediction,
        'recommendations': recommendations,
    })

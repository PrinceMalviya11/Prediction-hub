from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import DiabetesPredictionForm, HeartDiseasePredictionForm
from .utils import predict_diabetes, predict_heart_disease
from history.services import create_prediction_history
from prediction_hub.recommendations import get_recommendations


@login_required
def diabetes_prediction_view(request):
    if request.method == 'POST':
        form = DiabetesPredictionForm(request.POST)
        if form.is_valid():
            prediction = form.save(commit=False)
            prediction.user = request.user

            data = form.cleaned_data
            result = predict_diabetes(data)

            prediction.prediction_result = result['result']
            prediction.risk_percentage = result['risk_percentage']
            recommendations = get_recommendations(
                'Diabetes Prediction',
                result['result'],
                result['risk_percentage'],
            )
            prediction.health_suggestions = '\n'.join(recommendations)
            prediction.save()

            create_prediction_history(
                instance=prediction,
                module='Health',
                prediction_type='Diabetes Prediction',
                prediction_result=result['result'],
            )

            return redirect('health:diabetes_result', pk=prediction.pk)
    else:
        form = DiabetesPredictionForm()

    return render(request, 'health/diabetes_prediction.html', {'form': form})


@login_required
def diabetes_result_view(request, pk):
    prediction = get_object_or_404(request.user.diabetes_predictions, pk=pk)
    recommendations = get_recommendations(
        'Diabetes Prediction',
        prediction.prediction_result,
        prediction.risk_percentage,
    )
    return render(request, 'health/diabetes_result.html', {
        'prediction': prediction,
        'recommendations': recommendations,
    })


@login_required
def heart_prediction_view(request):
    if request.method == 'POST':
        form = HeartDiseasePredictionForm(request.POST)
        if form.is_valid():
            prediction = form.save(commit=False)
            prediction.user = request.user

            data = form.cleaned_data
            result = predict_heart_disease(data)

            prediction.prediction_result = result['result']
            prediction.risk_percentage = result['risk_percentage']
            recommendations = get_recommendations(
                'Heart Disease Prediction',
                result['result'],
                result['risk_percentage'],
            )
            prediction.preventive_suggestions = '\n'.join(recommendations)
            prediction.save()

            create_prediction_history(
                instance=prediction,
                module='Health',
                prediction_type='Heart Disease Prediction',
                prediction_result=result['result'],
            )

            return redirect('health:heart_result', pk=prediction.pk)
    else:
        form = HeartDiseasePredictionForm()

    return render(request, 'health/heart_prediction.html', {'form': form})


@login_required
def heart_result_view(request, pk):
    prediction = get_object_or_404(request.user.heart_predictions, pk=pk)
    recommendations = get_recommendations(
        'Heart Disease Prediction',
        prediction.prediction_result,
        prediction.risk_percentage,
    )
    return render(request, 'health/heart_result.html', {
        'prediction': prediction,
        'recommendations': recommendations,
    })

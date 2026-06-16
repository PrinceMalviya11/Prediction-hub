import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import PlacementPredictionForm, CareerRecommendationForm
from .utils import predict_placement, recommend_career
from history.services import create_prediction_history
from prediction_hub.recommendations import get_recommendations


@login_required
def placement_prediction_view(request):
    if request.method == 'POST':
        form = PlacementPredictionForm(request.POST)
        if form.is_valid():
            prediction = form.save(commit=False)
            prediction.user = request.user

            data = form.cleaned_data
            result = predict_placement(data)

            prediction.prediction_result = result['result']
            prediction.placement_probability = result['probability']
            recommendations = get_recommendations(
                'Student Placement',
                result['result'],
                result['probability'],
            )
            prediction.improvement_suggestions = '\n'.join(recommendations)
            prediction.save()

            create_prediction_history(
                instance=prediction,
                module='Education',
                prediction_type='Student Placement',
                prediction_result=result['result'],
            )

            return redirect('education:placement_result', pk=prediction.pk)
    else:
        form = PlacementPredictionForm()

    return render(request, 'education/placement_prediction.html', {'form': form})


@login_required
def placement_result_view(request, pk):
    prediction = get_object_or_404(request.user.placement_predictions, pk=pk)
    recommendations = get_recommendations(
        'Student Placement',
        prediction.prediction_result,
        prediction.placement_probability,
    )
    return render(request, 'education/placement_result.html', {
        'prediction': prediction,
        'recommendations': recommendations,
    })


@login_required
def career_recommendation_view(request):
    if request.method == 'POST':
        form = CareerRecommendationForm(request.POST)
        if form.is_valid():
            rec = form.save(commit=False)
            rec.user = request.user

            data = form.cleaned_data
            result = recommend_career(data)

            rec.recommended_careers = json.dumps(result['careers'])
            rec.save()

            create_prediction_history(
                instance=rec,
                module='Education',
                prediction_type='Career Recommendation',
                prediction_result=result['careers'][0]['name'] if result['careers'] else 'N/A',
            )

            return redirect('education:career_result', pk=rec.pk)
    else:
        form = CareerRecommendationForm()

    return render(request, 'education/career_recommendation.html', {'form': form})


@login_required
def career_result_view(request, pk):
    rec = get_object_or_404(request.user.career_recommendations, pk=pk)
    careers = json.loads(rec.recommended_careers) if rec.recommended_careers else []
    return render(request, 'education/career_result.html', {
        'recommendation': rec,
        'careers': careers
    })

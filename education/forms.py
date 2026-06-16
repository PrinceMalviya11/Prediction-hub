from django import forms
from .models import PlacementPrediction, CareerRecommendation


class PlacementPredictionForm(forms.ModelForm):
    class Meta:
        model = PlacementPrediction
        fields = [
            'ssc_percentage', 'hsc_percentage', 'degree_percentage',
            'work_experience', 'aptitude_score', 'communication_skills'
        ]
        widgets = {
            'ssc_percentage': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 75', 'min': '0', 'max': '100', 'step': '0.1'}),
            'hsc_percentage': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 80', 'min': '0', 'max': '100', 'step': '0.1'}),
            'degree_percentage': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 70', 'min': '0', 'max': '100', 'step': '0.1'}),
            'work_experience': forms.Select(attrs={'class': 'form-select'}),
            'aptitude_score': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 85', 'min': '0', 'max': '100', 'step': '0.1'}),
            'communication_skills': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rate 1-10', 'min': '1', 'max': '10'}),
        }
        labels = {
            'ssc_percentage': 'SSC Percentage (%)',
            'hsc_percentage': 'HSC Percentage (%)',
            'degree_percentage': 'Degree Percentage (%)',
            'work_experience': 'Work Experience',
            'aptitude_score': 'Aptitude Score',
            'communication_skills': 'Communication Skills (1-10)',
        }


class CareerRecommendationForm(forms.ModelForm):
    class Meta:
        model = CareerRecommendation
        fields = [
            'coding_skills', 'analytical_skills', 'communication_skills',
            'creativity_skills', 'programming_knowledge', 'math_skills',
            'domain_interest', 'academic_performance'
        ]
        widgets = {
            'coding_skills': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rate 1-10', 'min': '1', 'max': '10'}),
            'analytical_skills': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rate 1-10', 'min': '1', 'max': '10'}),
            'communication_skills': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rate 1-10', 'min': '1', 'max': '10'}),
            'creativity_skills': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rate 1-10', 'min': '1', 'max': '10'}),
            'programming_knowledge': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rate 1-10', 'min': '1', 'max': '10'}),
            'math_skills': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Rate 1-10', 'min': '1', 'max': '10'}),
            'domain_interest': forms.Select(attrs={'class': 'form-select'}),
            'academic_performance': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 75', 'min': '0', 'max': '100', 'step': '0.1'}),
        }
        labels = {
            'coding_skills': 'Coding Skills (1-10)',
            'analytical_skills': 'Analytical Skills (1-10)',
            'communication_skills': 'Communication Skills (1-10)',
            'creativity_skills': 'Creativity Skills (1-10)',
            'programming_knowledge': 'Programming Knowledge (1-10)',
            'math_skills': 'Math Skills (1-10)',
            'domain_interest': 'Preferred Domain',
            'academic_performance': 'Academic Performance (%)',
        }

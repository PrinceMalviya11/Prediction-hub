from django import forms
from .models import DiabetesPrediction, HeartDiseasePrediction


class DiabetesPredictionForm(forms.ModelForm):
    class Meta:
        model = DiabetesPrediction
        fields = [
            'pregnancies', 'glucose', 'blood_pressure', 'skin_thickness',
            'insulin', 'bmi', 'diabetes_pedigree', 'age'
        ]
        widgets = {
            'pregnancies': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 2', 'min': '0', 'max': '20'}),
            'glucose': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 120 mg/dL', 'min': '0'}),
            'blood_pressure': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 80 mmHg', 'min': '0'}),
            'skin_thickness': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 20 mm', 'min': '0'}),
            'insulin': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 80 μU/mL', 'min': '0'}),
            'bmi': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 25.5', 'step': '0.1', 'min': '0'}),
            'diabetes_pedigree': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 0.5', 'step': '0.001', 'min': '0'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 35', 'min': '1', 'max': '120'}),
        }
        labels = {
            'pregnancies': 'Pregnancies',
            'glucose': 'Glucose (mg/dL)',
            'blood_pressure': 'Blood Pressure (mmHg)',
            'skin_thickness': 'Skin Thickness (mm)',
            'insulin': 'Insulin (μU/mL)',
            'bmi': 'BMI (kg/m²)',
            'diabetes_pedigree': 'Diabetes Pedigree Function',
            'age': 'Age',
        }


class HeartDiseasePredictionForm(forms.ModelForm):
    class Meta:
        model = HeartDiseasePrediction
        fields = [
            'age', 'sex', 'chest_pain_type', 'resting_bp',
            'cholesterol', 'fasting_bs', 'ecg_results',
            'max_hr', 'exercise_angina'
        ]
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 55', 'min': '1', 'max': '120'}),
            'sex': forms.Select(attrs={'class': 'form-select'}),
            'chest_pain_type': forms.Select(attrs={'class': 'form-select'}),
            'resting_bp': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 130 mmHg', 'min': '0'}),
            'cholesterol': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 250 mg/dL', 'min': '0'}),
            'fasting_bs': forms.Select(attrs={'class': 'form-select'}),
            'ecg_results': forms.Select(attrs={'class': 'form-select'}),
            'max_hr': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 150 bpm', 'min': '0'}),
            'exercise_angina': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'resting_bp': 'Resting Blood Pressure (mmHg)',
            'cholesterol': 'Cholesterol (mg/dL)',
            'fasting_bs': 'Fasting Blood Sugar > 120 mg/dl',
            'ecg_results': 'Resting ECG Results',
            'max_hr': 'Maximum Heart Rate (bpm)',
            'exercise_angina': 'Exercise Induced Angina',
            'chest_pain_type': 'Chest Pain Type',
        }

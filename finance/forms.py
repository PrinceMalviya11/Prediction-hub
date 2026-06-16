from django import forms
from .models import LoanPrediction, CreditCardPrediction


class LoanPredictionForm(forms.ModelForm):
    class Meta:
        model = LoanPrediction
        fields = [
            'gender', 'married', 'dependents', 'education', 'self_employed',
            'applicant_income', 'coapplicant_income', 'loan_amount',
            'loan_term', 'credit_history', 'property_area'
        ]
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'married': forms.Select(attrs={'class': 'form-select'}),
            'dependents': forms.Select(
                choices=[(0, '0'), (1, '1'), (2, '2'), (3, '3+')],
                attrs={'class': 'form-select'}
            ),
            'education': forms.Select(attrs={'class': 'form-select'}),
            'self_employed': forms.Select(attrs={'class': 'form-select'}),
            'applicant_income': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 5000',
                'min': '0'
            }),
            'coapplicant_income': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 2000',
                'min': '0'
            }),
            'loan_amount': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 150 (in thousands)',
                'min': '1'
            }),
            'loan_term': forms.Select(
                choices=[
                    (12, '12 months'), (36, '36 months'), (60, '60 months'),
                    (84, '84 months'), (120, '120 months'), (180, '180 months'),
                    (240, '240 months'), (300, '300 months'), (360, '360 months'),
                    (480, '480 months'),
                ],
                attrs={'class': 'form-select'}
            ),
            'credit_history': forms.Select(
                choices=[(1, 'Good (1)'), (0, 'Bad (0)')],
                attrs={'class': 'form-select'}
            ),
            'property_area': forms.Select(attrs={'class': 'form-select'}),
        }
        labels = {
            'applicant_income': 'Applicant Income (₹)',
            'coapplicant_income': 'Co-applicant Income (₹)',
            'loan_amount': 'Loan Amount (in thousands)',
            'loan_term': 'Loan Term',
            'credit_history': 'Credit History',
            'property_area': 'Property Area',
            'self_employed': 'Self Employed',
        }


class CreditCardPredictionForm(forms.ModelForm):
    class Meta:
        model = CreditCardPrediction
        fields = [
            'age', 'annual_income', 'employment_status',
            'family_status', 'housing_type', 'education_level',
            'existing_credit'
        ]
        widgets = {
            'age': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 30',
                'min': '18', 'max': '100'
            }),
            'annual_income': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g. 50000',
                'min': '0'
            }),
            'employment_status': forms.Select(attrs={'class': 'form-select'}),
            'family_status': forms.Select(attrs={'class': 'form-select'}),
            'housing_type': forms.Select(attrs={'class': 'form-select'}),
            'education_level': forms.Select(attrs={'class': 'form-select'}),
            'existing_credit': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Number of existing credits',
                'min': '0', 'max': '20'
            }),
        }
        labels = {
            'annual_income': 'Annual Income (₹)',
            'employment_status': 'Employment Status',
            'family_status': 'Family Status',
            'housing_type': 'Housing Type',
            'education_level': 'Education Level',
            'existing_credit': 'Existing Credits',
        }

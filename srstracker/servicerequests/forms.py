from django import forms
from django.contrib.auth.models import User   # 👈 add this
from django.contrib.auth.forms import UserCreationForm
from .models import ServiceRequest

class ServiceRequestForm(forms.ModelForm):
    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = ServiceRequest
        fields = [
            'sr_number',
            'summary',
            'sr_assigned_date',
            'scheduled_date',
            'expected_complete_date',
            'assigned_to',
            'comments',
            'status_of_schedule',
            'crq',
            'priority',
            'status',
        ]
        widgets = {
            'sr_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter SR NO'}),
            'summary': forms.TextInput(attrs={'class': 'form-control'}),
            'sr_assigned_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'scheduled_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'expected_complete_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'assigned_to': forms.TextInput(attrs={'class': 'form-control'}),
            'comments': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'status_of_schedule': forms.TextInput(attrs={'class': 'form-control'}),
            'crq': forms.TextInput(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }

class UserRegisterForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password1', 'password2']

class UploadExcelForm(forms.Form):
    file = forms.FileField(
        label="Select Excel file",
        required=True,
        widget=forms.FileInput(attrs={'class': 'form-control'})
    )
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ('email', 'password1', 'password2')

class LoginForm(forms.Form):
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput)




from django import forms
from .models import ScrapPickupRequest

class ScrapImageForm(forms.ModelForm):
    class Meta:
        model = ScrapPickupRequest
        fields = ['image', 'note']

class ScrapPickupForm(forms.ModelForm):
    class Meta:
        model = ScrapPickupRequest
        fields = ['address', 'pickup_date', 'pickup_time_slot']
        widgets = {
            'pickup_date': forms.DateInput(attrs={'type': 'date'}),
            'pickup_time_slot': forms.Select(choices=[
                ('8:00 AM - 10:00 AM', '8:00 AM - 10:00 AM'),
                ('10:00 AM - 12:00 PM', '10:00 AM - 12:00 PM'),
                ('12:00 PM - 2:00 PM', '12:00 PM - 2:00 PM'),
                ('2:00 PM - 4:00 PM', '2:00 PM - 4:00 PM'),
                ('4:00 PM - 6:00 PM', '4:00 PM - 6:00 PM'),
            ])
        }

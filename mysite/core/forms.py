from django import forms 
from django.contrib.auth.forms import UserCreationForm 
from .models import User 
from .models import Job 
 
class RegisterForm(UserCreationForm): 
    role = forms.ChoiceField(choices=User.ROLE_CHOICES, widget=forms.RadioSelect) 
     
    class Meta: 
        model = User 
        fields = ['username', 'email', 'role', 'password1', 'password2'] 
     
    def save(self, commit=True): 
        user = super().save(commit=False) 
        user.email = self.cleaned_data.get('email', '') 
        user.role = self.cleaned_data['role'] 
        if commit: 
            user.save() 
        return user 
 
 
class JobForm(forms.ModelForm): 
    class Meta: 
        model = Job 
        fields = ['title', 'description', 'budget', 'deadline']
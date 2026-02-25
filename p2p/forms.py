from django import forms
from django.contrib.auth.models import User
from .models import Profile,Material,Availability

from django import forms
from django.contrib.auth.models import User

class UserRegistrationForm(forms.ModelForm):
    password1 = forms.CharField(label="Password", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirm Password", widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email']

    def clean_password2(self):
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match")
        return password2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])  # hashes password
        if commit:
            user.save()
        return user


class ProfileSetupForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ['bio', 'skills', 'experience', 'education', 'interest']  # all possible fields
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Write something about yourself...'}),
            'skills': forms.TextInput(attrs={'placeholder': 'Your key skills'}),
            'experience': forms.TextInput(attrs={'placeholder': 'Your experience'}),
            'education': forms.TextInput(attrs={'placeholder': 'Your education'}),
            'interest': forms.TextInput(attrs={'placeholder': 'Your interests'}),
        }

    def __init__(self, *args, **kwargs):
        role = kwargs.pop('role', None)  # pass role when initializing form
        super().__init__(*args, **kwargs)

        if role == 'mentor':
            # Hide mentee fields
            self.fields.pop('education')
            self.fields.pop('interest')
        elif role == 'mentee':
            # Hide mentor fields
            self.fields.pop('skills')
            self.fields.pop('experience')


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = ['title', 'description', 'file']

# Define choices for days of the week
DAYS_OF_WEEK = [
    ("Monday", "Monday"),
    ("Tuesday", "Tuesday"),
    ("Wednesday", "Wednesday"),
    ("Thursday", "Thursday"),
    ("Friday", "Friday"),
    ("Saturday", "Saturday"),
    ("Sunday", "Sunday"),
]

class AvailabilityForm(forms.ModelForm):
    day_of_week = forms.ChoiceField(
        choices=DAYS_OF_WEEK,
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    class Meta:
        model = Availability
        fields = ['day_of_week', 'start_time', 'end_time']
        widgets = {
            'start_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'end_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),

        }


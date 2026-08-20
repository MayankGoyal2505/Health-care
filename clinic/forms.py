from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Appointment, DoctorAvailability, Hospital, Patient


class HospitalRegistrationForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    password1 = forms.CharField(label='Password', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput)

    class Meta:
        model = Hospital
        fields = (
            'name', 'registration_number', 'phone', 'email', 'address', 'city',
            'treatments', 'opd_fee', 'emergency_fee', 'emergency_available',
        )
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'treatments': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Cardiology, maternity, emergency care'}),
        }

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError('That user ID is already in use.')
        return username

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get('password1') != cleaned_data.get('password2'):
            raise forms.ValidationError('The passwords do not match.')
        return cleaned_data

    def save(self, commit=True):
        user = User(username=self.cleaned_data['username'])
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
            hospital = super().save(commit=False)
            hospital.owner = user
            hospital.save()
            return user, hospital
        return user, super().save(commit=False)


class HospitalDetailsForm(forms.ModelForm):
    class Meta:
        model = Hospital
        fields = (
            'name', 'phone', 'email', 'address', 'city', 'treatments',
            'opd_fee', 'emergency_fee', 'emergency_available',
        )
        widgets = {
            'address': forms.Textarea(attrs={'rows': 3}),
            'treatments': forms.Textarea(attrs={'rows': 3}),
        }


class PatientProfileForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ('profile_picture',)


class DoctorAvailabilityForm(forms.ModelForm):
    class Meta:
        model = DoctorAvailability
        fields = ('doctor_name', 'specialty', 'available_date', 'start_time', 'end_time', 'appointment_slots')
        widgets = {
            'available_date': forms.DateInput(attrs={'type': 'date'}),
            'start_time': forms.TimeInput(attrs={'type': 'time'}),
            'end_time': forms.TimeInput(attrs={'type': 'time'}),
        }


class PatientRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=80)
    last_name = forms.CharField(max_length=80)
    email = forms.EmailField()
    date_of_birth = forms.DateField(widget=forms.DateInput(attrs={'type': 'date'}))
    phone = forms.CharField(max_length=30)

    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'date_of_birth', 'phone', 'password1', 'password2')

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            Patient.objects.create(
                user=user,
                first_name=self.cleaned_data['first_name'],
                last_name=self.cleaned_data['last_name'],
                email=self.cleaned_data['email'],
                date_of_birth=self.cleaned_data['date_of_birth'],
                phone=self.cleaned_data['phone'],
            )
        return user


class BookingForm(forms.ModelForm):
    hospital = forms.ModelChoiceField(queryset=Hospital.objects.all(), empty_label='Choose a hospital')
    scheduled_for = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'type': 'datetime-local'}),
    )

    class Meta:
        model = Appointment
        fields = ('hospital', 'scheduled_for', 'reason')
        widgets = {
            'reason': forms.TextInput(attrs={'placeholder': 'What would you like help with?'}),
        }

    def clean_scheduled_for(self):
        scheduled_for = self.cleaned_data['scheduled_for']
        from django.utils import timezone

        if scheduled_for <= timezone.now():
            raise forms.ValidationError('Choose a future date and time.')
        return scheduled_for
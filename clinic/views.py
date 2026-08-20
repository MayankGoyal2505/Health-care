from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.db import transaction
from django.shortcuts import redirect, render
from django.utils import timezone

from .forms import BookingForm, DoctorAvailabilityForm, HospitalDetailsForm, HospitalRegistrationForm, PatientProfileForm, PatientRegistrationForm
from .models import Appointment, Hospital, Patient


def landing(request):
    return render(request, 'clinic/landing.html')


def dashboard(request):
    if request.user.is_authenticated and request.user.hospitals.exists() and not hasattr(request.user, 'patient_profile'):
        return redirect('clinic:hospital_dashboard')
    today = timezone.localdate()
    patient = getattr(request.user, 'patient_profile', None)
    if request.user.is_staff:
        visible_appointments = Appointment.objects.select_related('patient')
        visible_patient_count = Patient.objects.count()
    else:
        visible_appointments = Appointment.objects.select_related('patient').filter(
            patient=patient,
        ) if patient else Appointment.objects.none()
        visible_patient_count = 1 if patient else 0
    appointments = visible_appointments if patient and not request.user.is_staff else visible_appointments.filter(scheduled_for__date=today)
    context = {
        'appointments': appointments,
        'today': today,
        'patient_count': visible_patient_count,
        'today_count': appointments.count(),
        'upcoming_count': visible_appointments.filter(
            scheduled_for__gte=timezone.now(),
            status__in=[Appointment.Status.PENDING, Appointment.Status.ACCEPTED, Appointment.Status.SCHEDULED],
        ).count(),
        'patient': patient,
        'reports': patient.reports.all() if patient else [],
    }
    return render(request, 'clinic/dashboard.html', context)


def register(request):
    if request.user.is_authenticated:
        if request.user.hospitals.exists():
            return redirect('clinic:hospital_dashboard')
        return redirect('clinic:dashboard')
    form = PatientRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            user = form.save()
        login(request, user)
        messages.success(request, 'Your patient account is ready.')
        return redirect('clinic:dashboard')
    return render(request, 'clinic/register.html', {'form': form})


def patient_login(request):
    if request.user.is_authenticated:
        if hasattr(request.user, 'patient_profile'):
            return redirect('clinic:dashboard')
        logout(request)
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if user.hospitals.exists():
            form.add_error(None, 'This is a hospital account. Use Hospital log in.')
            return render(request, 'clinic/login.html', {'form': form})
        login(request, user)
        return redirect(request.GET.get('next') or 'clinic:dashboard')
    return render(request, 'clinic/login.html', {'form': form})


@login_required
def patient_logout(request):
    logout(request)
    return redirect('clinic:landing')


def hospitals(request):
    hospital_list = Hospital.objects.prefetch_related('doctor_availability').all()
    return render(request, 'clinic/hospitals.html', {
        'hospitals': hospital_list,
        'today': timezone.localdate(),
    })


def hospital_login(request):
    if request.user.is_authenticated:
        if request.user.hospitals.exists():
            return redirect('clinic:hospital_dashboard')
        logout(request)
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        if not user.hospitals.exists():
            form.add_error(None, 'This login is for a hospital account.')
        else:
            login(request, user)
            return redirect('clinic:hospital_dashboard')
    return render(request, 'clinic/hospital_login.html', {'form': form})


def register_hospital(request):
    form = HospitalRegistrationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            user, hospital = form.save()
        login(request, user)
        messages.success(request, 'Hospital registered. Add doctor availability through admin.')
        return redirect('clinic:hospital_dashboard')
    return render(request, 'clinic/hospital_register.html', {'form': form})


def hospital_dashboard(request):
    if not request.user.is_authenticated:
        return redirect('clinic:hospital_login')
    hospitals_owned = Hospital.objects.filter(owner=request.user)
    if not hospitals_owned.exists():
        return redirect('clinic:dashboard')
    hospital = hospitals_owned.first()
    availability_form = DoctorAvailabilityForm(request.POST or None)
    if request.method == 'POST' and availability_form.is_valid():
        availability = availability_form.save(commit=False)
        availability.hospital = hospital
        availability.save()
        messages.success(request, 'Doctor availability published.')
        return redirect('clinic:hospital_dashboard')
    appointments = hospital.appointments.select_related('patient').order_by('-scheduled_for')
    return render(request, 'clinic/hospital_workspace.html', {
        'hospital': hospital,
        'appointments': appointments,
        'availability': hospital.doctor_availability.filter(available_date__gte=timezone.localdate()),
        'availability_form': availability_form,
        'patient_count': appointments.values('patient_id').distinct().count(),
        'today_count': appointments.filter(scheduled_for__date=timezone.localdate()).count(),
    })


def edit_hospital(request):
    if not request.user.is_authenticated:
        return redirect('clinic:hospital_login')
    hospital = Hospital.objects.filter(owner=request.user).first()
    if hospital is None:
        return redirect('clinic:dashboard')
    form = HospitalDetailsForm(request.POST or None, instance=hospital)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Hospital details updated.')
        return redirect('clinic:hospital_dashboard')
    return render(request, 'clinic/hospital_edit.html', {'form': form, 'hospital': hospital})


def update_appointment_status(request, appointment_id):
    if not request.user.is_authenticated:
        return redirect('clinic:hospital_login')
    appointment = Appointment.objects.filter(id=appointment_id, hospital__owner=request.user).first()
    if appointment and request.method == 'POST':
        status = request.POST.get('status')
        if status in Appointment.Status.values:
            appointment.status = status
            appointment.save(update_fields=['status'])
            messages.success(request, 'Appointment status updated.')
    return redirect('clinic:hospital_dashboard')


@login_required
def profile(request):
    patient = getattr(request.user, 'patient_profile', None)
    if patient is None:
        return redirect('clinic:dashboard')
    return render(request, 'clinic/profile.html', {
        'patient': patient,
        'reports': patient.reports.all(),
        'appointments': patient.appointments.order_by('-scheduled_for')[:5],
    })


@login_required
def update_profile(request):
    patient = getattr(request.user, 'patient_profile', None)
    if patient is None:
        return redirect('clinic:dashboard')
    form = PatientProfileForm(request.POST or None, request.FILES or None, instance=patient)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile picture updated.')
        return redirect('clinic:profile')
    return render(request, 'clinic/profile_edit.html', {'form': form, 'patient': patient})


@login_required
def book_appointment(request):
    if request.user.is_authenticated and request.user.hospitals.exists() and not hasattr(request.user, 'patient_profile'):
        return redirect('clinic:hospital_dashboard')
    patient = getattr(request.user, 'patient_profile', None)
    if patient is None:
        messages.error(request, 'Only patient accounts can book appointments.')
        return redirect('clinic:dashboard')
    form = BookingForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        appointment = form.save(commit=False)
        appointment.patient = patient
        appointment.save()
        messages.success(request, 'Your appointment request has been booked.')
        return redirect('clinic:dashboard')
    upcoming = patient.appointments.filter(
        scheduled_for__gte=timezone.now(),
        status__in=[Appointment.Status.PENDING, Appointment.Status.ACCEPTED, Appointment.Status.SCHEDULED],
    )
    return render(request, 'clinic/book.html', {'form': form, 'upcoming': upcoming})

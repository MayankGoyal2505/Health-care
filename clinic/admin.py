from django.contrib import admin

from .models import Appointment, DoctorAvailability, Hospital, MedicalReport, Patient


@admin.register(Hospital)
class HospitalAdmin(admin.ModelAdmin):
    list_display = ('name', 'city', 'registration_number', 'opd_fee', 'emergency_fee', 'emergency_available')
    search_fields = ('name', 'city', 'registration_number')
    list_filter = ('city', 'emergency_available')


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('last_name', 'first_name', 'phone', 'email', 'date_of_birth')
    search_fields = ('first_name', 'last_name', 'phone', 'email')


@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('appointment_number', 'patient', 'hospital', 'scheduled_for', 'reason', 'status')
    list_filter = ('status', 'scheduled_for')
    search_fields = ('patient__first_name', 'patient__last_name', 'reason')


@admin.register(DoctorAvailability)
class DoctorAvailabilityAdmin(admin.ModelAdmin):
    list_display = ('hospital', 'doctor_name', 'specialty', 'available_date', 'start_time', 'end_time', 'appointment_slots')
    list_filter = ('hospital', 'specialty', 'available_date')
    search_fields = ('hospital__name', 'doctor_name', 'specialty')


@admin.register(MedicalReport)
class MedicalReportAdmin(admin.ModelAdmin):
    list_display = ('patient', 'title', 'report_date', 'result')
    list_filter = ('report_date',)
    search_fields = ('patient__first_name', 'patient__last_name', 'title', 'result')

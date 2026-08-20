from django.db import models
from django.utils.dateparse import parse_datetime
from django.contrib.auth.models import User


class Patient(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='patient_profile',
        null=True,
        blank=True,
    )
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    profile_picture = models.FileField(upload_to='profile_pictures/', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['last_name', 'first_name']

    def __str__(self):
        return f'{self.first_name} {self.last_name}'


class Hospital(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE, related_name='hospitals')
    name = models.CharField(max_length=160)
    registration_number = models.CharField(max_length=80, unique=True)
    phone = models.CharField(max_length=30)
    email = models.EmailField()
    address = models.TextField()
    city = models.CharField(max_length=80)
    treatments = models.TextField(help_text='List treatments separated by commas.')
    opd_fee = models.DecimalField(max_digits=10, decimal_places=2)
    emergency_fee = models.DecimalField(max_digits=10, decimal_places=2)
    emergency_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name

    @property
    def treatment_list(self):
        return [item.strip() for item in self.treatments.split(',') if item.strip()]


class Appointment(models.Model):
    class Status(models.TextChoices):
        PENDING = 'pending', 'Pending review'
        ACCEPTED = 'accepted', 'Accepted'
        DECLINED = 'declined', 'Declined'
        SCHEDULED = 'scheduled', 'Scheduled'
        COMPLETED = 'completed', 'Completed'
        CANCELLED = 'cancelled', 'Cancelled'

    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    hospital = models.ForeignKey(Hospital, on_delete=models.SET_NULL, null=True, blank=True, related_name='appointments')
    appointment_number = models.PositiveIntegerField(null=True, blank=True)
    scheduled_for = models.DateTimeField()
    reason = models.CharField(max_length=160)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['scheduled_for']

    def __str__(self):
        return f'{self.patient} - {self.scheduled_for:%d %b %Y %H:%M}'

    def save(self, *args, **kwargs):
        if self.hospital_id and self.appointment_number is None:
            appointment_datetime = self.scheduled_for
            if isinstance(appointment_datetime, str):
                appointment_datetime = parse_datetime(appointment_datetime)
            self.appointment_number = Appointment.objects.filter(
                hospital_id=self.hospital_id,
                scheduled_for__date=appointment_datetime.date(),
            ).count() + 1
        super().save(*args, **kwargs)


class MedicalReport(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='reports')
    title = models.CharField(max_length=160)
    report_date = models.DateField()
    summary = models.TextField()
    result = models.CharField(max_length=160, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-report_date', '-created_at']

    def __str__(self):
        return f'{self.patient} - {self.title}'


class DoctorAvailability(models.Model):
    hospital = models.ForeignKey(Hospital, on_delete=models.CASCADE, related_name='doctor_availability')
    doctor_name = models.CharField(max_length=120)
    specialty = models.CharField(max_length=120)
    available_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()
    appointment_slots = models.PositiveIntegerField(default=10)

    class Meta:
        ordering = ['available_date', 'start_time', 'doctor_name']
        verbose_name_plural = 'Doctor availability'

    def __str__(self):
        return f'{self.doctor_name} - {self.hospital} - {self.available_date}'

    @property
    def booked_slots(self):
        return self.hospital.appointments.filter(
            scheduled_for__date=self.available_date,
            reason__startswith=f'[{self.doctor_name}]',
        ).exclude(status=Appointment.Status.CANCELLED).count()

    @property
    def available_slots(self):
        return max(self.appointment_slots - self.booked_slots, 0)

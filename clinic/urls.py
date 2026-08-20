from django.urls import path

from . import views

app_name = 'clinic'

urlpatterns = [
    path('', views.landing, name='landing'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('register/', views.register, name='register'),
    path('login/', views.patient_login, name='login'),
    path('hospital-login/', views.hospital_login, name='hospital_login'),
    path('logout/', views.patient_logout, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.update_profile, name='profile_edit'),
    path('hospital-dashboard/', views.hospital_dashboard, name='hospital_dashboard'),
    path('hospital-dashboard/edit/', views.edit_hospital, name='edit_hospital'),
    path('hospital-dashboard/appointments/<int:appointment_id>/status/', views.update_appointment_status, name='update_appointment_status'),
    path('book/', views.book_appointment, name='book'),
    path('hospitals/', views.hospitals, name='hospitals'),
    path('hospitals/register/', views.register_hospital, name='register_hospital'),
]

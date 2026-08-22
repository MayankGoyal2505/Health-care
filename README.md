# Healthcare Management System

A Django-based web application for managing patient appointments, medical records, and hospital operations.

## Overview

The Healthcare Management System is a comprehensive platform designed to streamline healthcare services by connecting patients with hospitals and managing medical appointments and reports efficiently.

## Features

### Patient Features
- **User Registration & Authentication**: Secure patient registration and login system
- **Profile Management**: Create and manage patient profiles with contact information and profile pictures
- **Appointment Booking**: Browse hospitals and book medical appointments
- **Appointment Tracking**: View appointment status and history
- **Medical Reports**: Access personal medical reports and test results
- **Hospital Search**: Search and filter hospitals by available treatments

### Hospital Features
- **Hospital Registration**: Register hospital with detailed information
- **Dashboard**: Hospital-specific dashboard for managing operations
- **Appointment Management**: View, accept, decline, and manage patient appointments
- **Service Management**: Define available treatments and pricing (OPD and emergency fees)
- **Emergency Services**: Toggle emergency service availability
- **Staff Management**: Manage hospital staff and operations

### System Features
- **Role-based Access Control**: Different interfaces for patients and hospitals
- **Appointment Numbering**: Automatic appointment number generation per hospital per day
- **Appointment Status Tracking**: Track appointments through multiple statuses (Pending, Accepted, Declined, Scheduled, Completed, Cancelled)
- **Responsive Design**: Mobile-friendly interface

## Project Structure

```
HealthCare/
├── clinic/                          # Main Django app
│   ├── migrations/                  # Database migrations
│   ├── templates/                   # HTML templates
│   │   ├── clinic/                  # Clinic-related templates
│   │   └── registration/            # Authentication templates
│   ├── models.py                    # Database models
│   ├── views.py                     # View logic
│   ├── urls.py                      # URL routing
│   ├── forms.py                     # Form definitions
│   ├── admin.py                     # Admin configuration
│   ├── apps.py                      # App configuration
│   └── __init__.py
├── HealthCare/                      # Project settings
│   ├── settings.py                  # Django configuration
│   ├── urls.py                      # Main URL router
│   ├── asgi.py                      # ASGI configuration
│   ├── wsgi.py                      # WSGI configuration
│   └── __init__.py
├── media/                           # User-uploaded files
│   └── profile_pictures/            # Patient profile pictures
├── static/                          # Static files (CSS, JS, images)
│   └── clinic/
│       └── dashboard.css            # Dashboard styling
├── db.sqlite3                       # SQLite database
├── manage.py                        # Django management script
└── requirements.txt                 # Python dependencies
```

## Database Models

### Patient
- User profile for patients
- Stores personal information (name, DOB, contact details)
- Profile picture support
- Links to appointments and medical reports

### Hospital
- Hospital details and registration information
- Services offered (treatments, fees)
- Emergency service availability
- Links to appointments

### Appointment
- Booking details between patient and hospital
- Appointment number generation per hospital per day
- Status tracking (Pending, Accepted, Declined, Scheduled, Completed, Cancelled)
- Scheduled date/time and reason for visit

### MedicalReport
- Patient medical test results and reports
- Report date and summary information
- Test results documentation

## Installation

### Prerequisites
- Python 3.8+
- pip (Python package manager)

### Setup Instructions

1. **Clone the Repository**
   ```bash
   cd "Health Care"
   ```

2. **Create Virtual Environment** (Optional but recommended)
   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Apply Database Migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create Superuser** (Optional for admin access)
   ```bash
   python manage.py createsuperuser
   ```

6. **Run Development Server**
   ```bash
   python manage.py runserver
   ```

   The application will be available at `http://localhost:8000`

## Usage

### As a Patient
1. Visit the landing page at `/`
2. Click "Register" to create a new patient account
3. Log in with your credentials
4. Complete your profile with personal details
5. Browse hospitals at `/hospitals/`
6. Book an appointment at `/book/`
7. Track your appointments in the dashboard

### As a Hospital
1. Visit `/hospitals/register/` to register your hospital
2. Log in at `/hospital-login/`
3. Access your dashboard at `/hospital-dashboard/`
4. Manage appointments and update their status
5. View and edit hospital details

### Admin Access
1. Access Django admin at `/admin/`
2. Log in with superuser credentials
3. Manage users, patients, hospitals, appointments, and reports

## URL Routes

| Route | Description |
|-------|-------------|
| `/` | Landing page |
| `/register/` | Patient registration |
| `/login/` | Patient login |
| `/hospital-login/` | Hospital login |
| `/logout/` | User logout |
| `/dashboard/` | Patient/Admin dashboard |
| `/profile/` | Patient profile view |
| `/profile/edit/` | Update patient profile |
| `/book/` | Book appointment |
| `/hospitals/` | Browse hospitals |
| `/hospitals/register/` | Hospital registration |
| `/hospital-dashboard/` | Hospital dashboard |
| `/hospital-dashboard/edit/` | Edit hospital details |
| `/admin/` | Django admin panel |

## Technologies Used

- **Backend**: Django 6.1
- **Database**: SQLite (default)
- **Frontend**: HTML, CSS, JavaScript
- **Authentication**: Django's built-in authentication system

## Configuration

Key settings are located in [HealthCare/settings.py](HealthCare/settings.py):

- `DEBUG = True` - Development mode (disable in production)
- `ALLOWED_HOSTS` - Add your domain/IP for production
- `SECRET_KEY` - Change this for production
- `DATABASES` - Configure database connection
- `INSTALLED_APPS` - List of installed Django applications
- `STATIC_URL` - Static files URL path
- `MEDIA_URL` - Media files URL path

## Security Notes

⚠️ **Important for Production**:
- Change `SECRET_KEY` to a secure random value
- Set `DEBUG = False`
- Update `ALLOWED_HOSTS` with production domain
- Use environment variables for sensitive data
- Set up HTTPS/SSL
- Configure proper database (PostgreSQL recommended)
- Add CSRF protection for forms
- Implement rate limiting for authentication endpoints

## Future Enhancements

- Payment integration for appointment booking
- Email notifications for appointment status changes
- SMS reminders for scheduled appointments
- Prescription management
- Telemedicine capabilities
- Advanced reporting and analytics
- Mobile application
- Doctor/Staff profiles and scheduling
- Appointment cancellation by patients

## Troubleshooting

### Database Issues
```bash
python manage.py migrate
python manage.py makemigrations clinic
```

### Static Files Not Loading
```bash
python manage.py collectstatic
```

### Permission Denied Errors
- Ensure proper file permissions in project directory
- Check database file permissions in current directory

## Support & Contribution

For issues, questions, or contributions, please contact the development team or submit feedback.

## License

This project is created for educational and healthcare management purposes.

---

**Version**: 1.0  
**Last Updated**: 2026-08-22

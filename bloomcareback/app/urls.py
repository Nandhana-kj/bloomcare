# app/urls.py

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token


from .views import (
    register_user,
    ProfileViewSet,
    PregnancyUpdateViewSet,
    DietPlanViewSet,
    HealthRecordViewSet,
    get_user_details,
    DoctorViewSet,
    doctor_profile,
    doctor_today_appointments,
    doctor_notes,
    doctor_prescriptions,
    AppointmentViewSet,
    doctor_booked_patients,
    doctor_get_appointment_patient,
    add_prescription,
    mother_prescriptions,
    mothers_list,
    mother_notes,
)

# -------------------------------
# Router registrations
# -------------------------------
router = DefaultRouter()
router.register("profiles", ProfileViewSet, basename="profile")
router.register("pregnancy-updates", PregnancyUpdateViewSet, basename="pregnancyupdate")
router.register("diet-plans", DietPlanViewSet, basename="dietplan")
router.register("health-records", HealthRecordViewSet, basename="healthrecord")
router.register("doctors", DoctorViewSet, basename="doctor")
router.register("appointments", AppointmentViewSet, basename="appointment")  # /api/appointments/

# -------------------------------
# URL patterns
# -------------------------------
urlpatterns = [

    # Authentication & register
    path('register/', register_user, name='api-register'),
    path('token-auth/', obtain_auth_token, name='api-token-auth'),

    # User details
    path('users/<str:username>/', get_user_details, name='get-user-details'),

    # Doctor profile
    path("doctors/profile/", doctor_profile, name="doctor-profile"),

    # Doctor today's appointments
    # path('doctors/today/', doctor_today_appointments, name='doctor-today'),
    path("doctors/today/", doctor_today_appointments),



    # Doctor notes
    path("doctors/notes/", doctor_notes, name="doctor-notes"),

    # Doctor prescriptions
    path("doctors/prescriptions/", doctor_prescriptions, name="doctor-prescriptions"),


    path("doctors/booked-patients/", doctor_booked_patients),

    path("doctors/appointment/<int:appointment_id>/patient/", doctor_get_appointment_patient),

   path("doctor/add-prescription/", add_prescription),

   path("appointments/my-prescriptions/", mother_prescriptions, name="mother-prescriptions"),
   path("mothers/", mothers_list),

#    path("api/mother_notes/", mother_notes, name="mother_notes"),
   path("mother_notes/", mother_notes, name="mother_notes"),





   

    



    # Router URLs
    path('', include(router.urls)),
]

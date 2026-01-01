from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

# Profile for each pregnant user
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    age = models.IntegerField()
    due_date = models.DateField()
    weight = models.FloatField()
    height = models.FloatField()
    contact_number = models.CharField(max_length=15)

    def __str__(self):
        return self.user.username

    @property
    def user_type(self):
        return "pregnant_user"

# Doctor model
class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    specialization = models.CharField(max_length=100)
    hospital_name = models.CharField(max_length=150)
    experience_years = models.IntegerField()
    contact_number = models.CharField(max_length=15)
    available_days = models.CharField(max_length=100)
    available_time_from = models.TimeField()
    available_time_to = models.TimeField()

    def __str__(self):
        return f"Dr. {self.user.first_name} - {self.specialization}"

    @property
    def user_type(self):
        return "doctor"



# Weekly pregnancy updates
class PregnancyUpdate(models.Model):
    week_number = models.IntegerField()
    title = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return f"Week {self.week_number}: {self.title}"


# Diet recommendations
class DietPlan(models.Model):
    week_number = models.IntegerField()
    food_items = models.TextField()
    nutrition_tips = models.TextField()

    def __str__(self):
        return f"Diet Plan - Week {self.week_number}"


# Health tracking details
class HealthRecord(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    date = models.DateField(auto_now_add=True)
    blood_pressure = models.CharField(max_length=10)
    sugar_level = models.FloatField()
    symptoms = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} - {self.date}"


# Doctor appointment management
class Appointment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    hospital_name = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.user.username} with {self.doctor.user.username} on {self.appointment_date}"



    

    # -------------------------
# NEW MODELS ADDED BELOW
# -------------------------



# Doctor schedule (optional but useful)
class DoctorSchedule(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    day = models.CharField(max_length=20)  # Monday, Tuesday, etc.
    start_time = models.TimeField()
    end_time = models.TimeField()

    def __str__(self):
        return f"{self.doctor.user.first_name} - {self.day}"


# Doctor notes for mother health tracking
class DoctorNotes(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    note = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Note by {self.doctor.user.username} for {self.user.username}"
    
    # Prescription

class Prescription(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # ✔ required
    medicine_name = models.CharField(max_length=255)
    dosage = models.CharField(max_length=255, default="1 tablet")
    instructions = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.medicine_name} for {self.user.username}"




# Create your models here.

from django.contrib import admin
from .models import Profile, PregnancyUpdate, DietPlan, HealthRecord, Appointment,Doctor, DoctorSchedule,DoctorNotes,Prescription

admin.site.register(Profile)
admin.site.register(PregnancyUpdate)
admin.site.register(DietPlan)
admin.site.register(HealthRecord)
admin.site.register(Appointment)
admin.site.register(Doctor)
admin.site.register(DoctorSchedule)
admin.site.register(DoctorNotes)
admin.site.register(Prescription)


# Register your models here.

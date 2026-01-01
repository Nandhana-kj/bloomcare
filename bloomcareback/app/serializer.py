from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile, PregnancyUpdate, DietPlan, HealthRecord, Appointment, Doctor
from .models import DoctorNotes,Prescription

# ------------------------------
# Register Serializer
# ------------------------------
class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ['age', 'due_date', 'weight', 'height', 'contact_number']


class RegisterSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer()

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'profile']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        profile_data = validated_data.pop('profile')
        user = User.objects.create_user(**validated_data)
        Profile.objects.create(user=user, **profile_data)
        return user


# ------------------------------
# User Serializer with user_type
# ------------------------------
class UserSerializer(serializers.ModelSerializer):
    is_doctor = serializers.SerializerMethodField()
    user_type = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'is_doctor', 'user_type']

    def get_is_doctor(self, obj):
        return hasattr(obj, 'doctor')

    def get_user_type(self, obj):
        if hasattr(obj, 'doctor'):
            return "doctor"
        elif hasattr(obj, 'profile'):
            return "pregnant_user"
        return "unknown"


# ------------------------------
# Other serializers
# ------------------------------
class ProfileDetailSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Profile
        fields = '__all__'


class PregnancyUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = PregnancyUpdate
        fields = '__all__'


class DietPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = DietPlan
        fields = '__all__'


class HealthRecordSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = HealthRecord
        fields = '__all__'


# ------------------------------
# Doctor Serializer
# ------------------------------
class DoctorSerializer(serializers.ModelSerializer):
    user = UserSerializer(read_only=True)

    class Meta:
        model = Doctor
        fields = ["id", "user", "specialization", "hospital_name", "experience_years"]


# ------------------------------
# Appointment Serializer
# ------------------------------
class AppointmentSerializer(serializers.ModelSerializer):
    doctor = DoctorSerializer(read_only=True)
    doctor_id = serializers.PrimaryKeyRelatedField(
        queryset=Doctor.objects.all(),
        write_only=True,
    )
    user = UserSerializer(read_only=True)

    class Meta:
        model = Appointment
        fields = [
            "id",
            "user",
            "doctor",
            "doctor_id",
            "appointment_date",
            "appointment_time",
            "hospital_name",
            "notes",
        ]
        read_only_fields = ["hospital_name", "user"]

    def create(self, validated_data):
        request = self.context.get('request')
        doctor = validated_data.pop("doctor_id")
        validated_data["doctor"] = doctor
        validated_data["hospital_name"] = doctor.hospital_name

        if request and hasattr(request, "user"):
            validated_data["user"] = request.user

        return super().create(validated_data)

    def update(self, instance, validated_data):
        if "doctor_id" in validated_data:
            doctor = validated_data.pop("doctor_id")
            validated_data["doctor"] = doctor
            validated_data["hospital_name"] = doctor.hospital_name
        
        return super().update(instance, validated_data)





# serializers.py — add this near other serializers
class DoctorNotesSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = DoctorNotes
        fields = ['id', 'note', 'doctor_name', 'created_at']

    def get_doctor_name(self, obj):
        if obj.doctor and obj.doctor.user:
            first = obj.doctor.user.first_name or ""
            last = obj.doctor.user.last_name or ""
            username = obj.doctor.user.username
            name = f"{first} {last}".strip()
            return f"Dr. {name}" if name else f"Dr. {username}"
        return "Unknown Doctor"

    def get_mother_name(self, obj):
        if obj.user:  # the mother
            return obj.user.username
        return "Unknown Mother"

class PrescriptionSerializer(serializers.ModelSerializer):
    doctor_name = serializers.SerializerMethodField()

    class Meta:
        model = Prescription
        fields = "__all__"  # keep all fields, plus add doctor_name

    def get_doctor_name(self, obj):
        if obj.doctor and obj.doctor.user:
            return f"Dr. {obj.doctor.user.first_name} {obj.doctor.user.last_name}".strip()
        return "Unknown Doctor"





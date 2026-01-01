from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action, api_view, permission_classes, authentication_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.authentication import TokenAuthentication
from rest_framework.authtoken.models import Token
from datetime import date,timezone
from datetime import datetime
from django.contrib.auth.models import User

from .models import (
    Profile,
    PregnancyUpdate,
    DietPlan,
    HealthRecord,
    Appointment,
    Doctor,
    DoctorNotes,
    Prescription
    
)

from .serializer import (
    UserSerializer,
    ProfileSerializer,
    RegisterSerializer,
    PregnancyUpdateSerializer,
    DietPlanSerializer,
    HealthRecordSerializer,
    AppointmentSerializer,
    DoctorSerializer,
    DoctorNotesSerializer,
    PrescriptionSerializer,
)

# ---------------------------------------------------
# Get user details
# ---------------------------------------------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def get_user_details(request, username):
    try:
        user = User.objects.get(username=username)
        serializer = UserSerializer(user)
        return Response(serializer.data)
    except User.DoesNotExist:
        return Response({"error": "User not found"}, status=404)


# ---------------------------------------------------
# Register user
# ---------------------------------------------------
@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):
    data = request.data
    serializer = RegisterSerializer(data=data)
    if serializer.is_valid():
        user = serializer.save()
        token, _ = Token.objects.get_or_create(user=user)
        return Response({
            "message": "Registration successful",
            "token": token.key,
            "user": UserSerializer(user).data
        }, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# ---------------------------------------------------
# Profile ViewSet
# ---------------------------------------------------
class ProfileViewSet(viewsets.ModelViewSet):
    queryset = Profile.objects.all()
    serializer_class = ProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Profile.objects.filter(user=self.request.user)


# ---------------------------------------------------
# Pregnancy Updates
# ---------------------------------------------------
class PregnancyUpdateViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = PregnancyUpdate.objects.all().order_by("week_number")
    serializer_class = PregnancyUpdateSerializer
    permission_classes = [AllowAny]


# ---------------------------------------------------
# Diet Plans
# ---------------------------------------------------
class DietPlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = DietPlan.objects.all().order_by("week_number")
    serializer_class = DietPlanSerializer
    permission_classes = [AllowAny]


# ---------------------------------------------------
# Health Records
# ---------------------------------------------------
class HealthRecordViewSet(viewsets.ModelViewSet):
    queryset = HealthRecord.objects.all()
    serializer_class = HealthRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return HealthRecord.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ---------------------------------------------------
# Doctor ViewSet
# ---------------------------------------------------
class DoctorViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Doctor.objects.all()
    serializer_class = DoctorSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        user = self.request.user
        if hasattr(user, 'doctor'):
            return Doctor.objects.filter(user=user)
        return Doctor.objects.all()


# ---------------------------------------------------
# Doctor Profile
# ---------------------------------------------------
@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def doctor_profile(request):
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        return Response({"error": "Doctor profile not found"}, status=404)

    serializer = DoctorSerializer(doctor)
    return Response(serializer.data)


# ---------------------------------------------------
# Doctor Notes
# ---------------------------------------------------
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def doctor_notes(request):
    try:
        doctor = request.user.doctor
    except Doctor.DoesNotExist:
        return Response({"error": "Doctor not found"}, status=404)

    if request.method == 'GET':
        notes = DoctorNotes.objects.filter(doctor=doctor)
        data = [
            {
                "id": note.id,
                "mother": note.mother.username,
                "note": note.note,
                "date": note.date
            }
            for note in notes
        ]
        return Response(data)

    if request.method == 'POST':
        mother_id = request.data.get('mother_id')
        note_text = request.data.get('note')

        try:
            mother = User.objects.get(id=mother_id)
        except User.DoesNotExist:
            return Response({"error": "Mother not found"}, status=404)

        DoctorNotes.objects.create(
            doctor=doctor,
            mother=mother,
            note=note_text
        )

        return Response({"message": "Note added successfully"}, status=201)

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def doctor_prescriptions(request):
    # get doctor
    try:
        doctor = request.user.doctor
    except Doctor.DoesNotExist:
        return Response({"error": "Doctor not found"}, status=404)

    # GET -> list of prescriptions
    if request.method == 'GET':
        prescriptions = Prescription.objects.filter(doctor=doctor).order_by('-id')
        data = [
            {
                "id": presc.id,
                "mother": presc.mother.username,
                "medicines": presc.medicines,
                "dosage_instructions": presc.dosage_instructions,
                "date": presc.date.strftime("%Y-%m-%d")
            }
            for presc in prescriptions
        ]
        return Response(data)

    # POST -> add a new prescription
    if request.method == 'POST':
        mother_id = request.data.get('mother_id')
        medicines = request.data.get('medicines')
        dosage = request.data.get('dosage_instructions')

        if not mother_id or not medicines or not dosage:
            return Response({"error": "All fields are required"}, status=400)

        # find mother
        try:
            mother = User.objects.get(id=mother_id)
        except User.DoesNotExist:
            return Response({"error": "Mother not found"}, status=404)

        Prescription.objects.create(
            doctor=doctor,
            mother=mother,
            medicines=medicines,
            dosage_instructions=dosage
        )

        return Response({"message": "Prescription added successfully"}, status=201)



# ---------------------------------------------------
# Book Appointment
# ---------------------------------------------------
class AppointmentViewSet(viewsets.ModelViewSet):
    serializer_class = AppointmentSerializer
    permission_classes = [IsAuthenticated]
    authentication_classes = [TokenAuthentication]

    def get_queryset(self):
        return Appointment.objects.filter(
            user=self.request.user
        ).order_by("-appointment_date", "-appointment_time")

    def get_serializer_context(self):
        # Pass request to serializer
        context = super().get_serializer_context()
        context.update({"request": self.request})
        return context

    def perform_create(self, serializer):
        # Serializer will handle doctor_id, user, hospital_name
        serializer.save()

    def perform_update(self, serializer):
        serializer.save()

    # Upcoming Appointments
    @action(detail=False, methods=["get"])
    def upcoming(self, request):
        today = date.today()
        qs = self.get_queryset().filter(
            appointment_date__gte=today
        ).order_by("appointment_date", "appointment_time")
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)

    # Past Appointments
    @action(detail=False, methods=["get"])
    def past(self, request):
        today = date.today()
        qs = self.get_queryset().filter(
            appointment_date__lt=today
        ).order_by("-appointment_date", "-appointment_time")
        serializer = self.get_serializer(qs, many=True)
        return Response(serializer.data)


# ---------------------------------------------------
# Doctor - Today’s Appointments
# ---------------------------------------------------
@api_view(["GET"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def doctor_today_appointments(request):
    print("\n========== Today Appointments Debug ==========")
    print("Logged in user:", request.user)

    # 1️⃣ Get doctor linked to logged-in user
    doctor = Doctor.objects.filter(user=request.user).first()
    print("Doctor object:", doctor)

    if not doctor:
        print("❌ No doctor found for this user")
        return Response([])

    # 2️⃣ Today's date
    today = date.today()
    print("Today:", today)

    # 3️⃣ Fetch appointments
    appointments = Appointment.objects.filter(
        doctor=doctor,
        appointment_date=today
    ).select_related("user")

    print("Appointments count:", appointments.count())

    # Debug each appointment
    for a in appointments:
        print("--- APPOINTMENT ---")
        print("User:", a.user.username)
        print("Doctor:", a.doctor)
        print("Date:", a.appointment_date)
        print("Time:", a.appointment_time)

    # 4️⃣ Serialize
    serializer = AppointmentSerializer(appointments, many=True)
    print("Serialized data:", serializer.data)

    print("===============================================\n")

    return Response(serializer.data)










# views.py additions / replacements (copy-paste into file)

# Import at top if not already present:
# from .models import DoctorNotes
# from .serializer import DoctorNotesSerializer

# ---------------------------------------------------

# ---------------------------------------------------

# --------------------------
# Doctor: GET all notes, POST new note
# --------------------------
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def doctor_notes(request):
    # Get logged-in doctor
    try:
        doctor = request.user.doctor
    except Exception:
        return Response({"error": "Doctor not found"}, status=404)

    # -----------------------
    # GET → Show all notes by doctor
    # -----------------------
    if request.method == "GET":
        notes = DoctorNotes.objects.filter(doctor=doctor).order_by('-created_at')
        serializer = DoctorNotesSerializer(notes, many=True)
        return Response(serializer.data)

    # -----------------------
    # POST → Add note
    # -----------------------
    mother_id = (
        request.data.get('mother') or 
        request.data.get('mother_id')
    )  # FIXED: accept both

    note_text = request.data.get('note')

    if not mother_id or not note_text:
        return Response({"error": "mother and note are required"}, status=400)

    # Get mother user
    try:
        mother = User.objects.get(id=mother_id)
    except User.DoesNotExist:
        return Response({"error": "Mother not found"}, status=404)

    # Save note
    note = DoctorNotes.objects.create(
        doctor=doctor,
        user=mother,
        note=note_text
    )

    serializer = DoctorNotesSerializer(note)
    return Response(serializer.data, status=201)
    



@api_view(["GET"])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def doctor_booked_patients(request):
    doctor = Doctor.objects.filter(user=request.user).first()
    if not doctor:
        return Response({"error": "Doctor profile not found"}, status=404)

    today = date.today()

    # fetch today's & upcoming appointments
    appointments = Appointment.objects.filter(
        doctor=doctor,
        appointment_date__gte=today
    ).select_related("user").order_by("appointment_date", "appointment_time")

    patients = []
    for app in appointments:
        patients.append({
            "appointment_id": app.id,
            "mother_id": app.user.id,
            "mother_name": app.user.username,
            "appointment_date": app.appointment_date,
            "appointment_time": app.appointment_time,
        })

    return Response(patients)



@api_view(["GET"])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def doctor_get_appointment_patient(request, appointment_id):
    doctor = Doctor.objects.filter(user=request.user).first()
    if not doctor:
        return Response({"error": "Doctor not found"}, status=404)

    try:
        appointment = Appointment.objects.get(id=appointment_id, doctor=doctor)
    except Appointment.DoesNotExist:
        return Response({"error": "Appointment not found"}, status=404)

    patient = appointment.user

    return Response({
        "appointment_id": appointment.id,
        "mother_id": patient.id,
        "mother_name": patient.username,
        "appointment_date": appointment.appointment_date,
        "appointment_time": appointment.appointment_time
    })



# -----------------------------
# ADD PRESCRIPTION (FIXED API)
# -----------------------------
@api_view(["POST"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def add_prescription(request):
    # Only doctors can add
    try:
        doctor = Doctor.objects.get(user=request.user)
    except Doctor.DoesNotExist:
        return Response({"error": "Only doctors can add prescriptions."},
                        status=status.HTTP_403_FORBIDDEN)

    # request fields
    mother_id = request.data.get("user")
    medicine = request.data.get("medicine_name")
    dosage = request.data.get("dosage")
    instructions = request.data.get("instructions")

    if not mother_id or not medicine or not dosage:
        return Response({"error": "All fields are required."}, status=400)

    # Find mother
    try:
        mother = User.objects.get(id=mother_id)
    except User.DoesNotExist:
        return Response({"error": "Mother not found"}, status=404)

    # Create prescription
    prescription = Prescription.objects.create(
        doctor=doctor,
        user=mother,
        medicine_name=medicine,
        dosage=dosage,
        instructions=instructions
    )

    return Response({
        "message": "Prescription sent successfully",
        "prescription": PrescriptionSerializer(prescription).data
    }, status=201)



# -------------------------- # Doctor: fetch mothers list # -------------------------- 
@api_view(['GET'])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication]) 
def mothers_list(request):
     mothers = User.objects.filter(profile__isnull=False).distinct()
     data = [{"id": u.id, "username": u.username, "first_name": u.first_name,
               "email": u.email} for u in mothers]
     return Response(data)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
@authentication_classes([TokenAuthentication])
def mother_notes(request):
    """
    Get all notes sent by doctors to the logged-in mother.
    """
    notes = DoctorNotes.objects.filter(user=request.user).order_by('-created_at')
    serializer = DoctorNotesSerializer(notes, many=True)
    return Response(serializer.data)



# -----------------------------
# FETCH PRESCRIPTIONS FOR MOTHER
# -----------------------------
@api_view(["GET"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def get_my_prescriptions(request):
    prescriptions = Prescription.objects.filter(user=request.user).order_by("-created_at")
    return Response(PrescriptionSerializer(prescriptions, many=True).data)



@api_view(["GET"])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAuthenticated])
def mother_prescriptions(request):
    prescriptions = Prescription.objects.filter(user=request.user).order_by("-created_at")
    serializer = PrescriptionSerializer(prescriptions, many=True)
    return Response(serializer.data)











    







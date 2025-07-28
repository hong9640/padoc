print("DEBUG: Importing app.models.users...")
from .users import User
print("DEBUG: app.models.users imported.")

print("DEBUG: Importing app.models.doctor...")
from .doctors import Doctor
print("DEBUG: app.models.doctor imported.")

print("DEBUG: Importing app.models.user_doctor_access...")
from .user_doctor_access import UserDoctorAccess
print("DEBUG: app.models.user_doctor_access imported.")

print("DEBUG: Importing app.models.doctor_user_view_setting...")
from .doctor_user_view_settings import DoctorUserViewSetting
print("DEBUG: app.models.doctor_user_view_setting imported.")

print("DEBUG: Importing app.models.voice_information...")
from .voice_informations import VoiceInformation
print("DEBUG: app.models.voice_information imported.")

print("DEBUG: Importing app.models.doctor_notes...")
from .doctor_notes import DoctorNote
print("DEBUG: app.models.doctor_notes imported.")

print("DEBUG: Importing app.models.calendar_event...")
from .calendar_events import CalendarEvent
print("DEBUG: app.models.calendar_event imported.")

print("DEBUG: All models in app.models.__init__.py processed.")
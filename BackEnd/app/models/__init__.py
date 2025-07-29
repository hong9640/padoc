from .users import User, UserCreate, UserRead, UserUpdate
from .doctors import Doctor, DoctorCreate, DoctorRead, DoctorUpdate
from .calendar_events import CalendarEvent, CalendarEventCreate, CalendarEventRead, CalendarEventUpdate
from .doctor_notes import DoctorNote, DoctorNoteCreate, DoctorNoteUpdate, DoctorNoteRead
from .doctor_user_view_settings import DoctorUserViewSetting, DoctorUserViewSettingCreate, DoctorUserViewSettingRead, DoctorUserViewSettingUpdate
from .user_doctor_access import UserDoctorAccess, UserDoctorAccessCreate, UserDoctorAccessRead, UserDoctorAccessUpdate
from .voice_informations import VoiceInformation, VoiceInformationCreate, VoiceInformationRead, VoiceInformationUpdate

# 모든 테이블 모델의 관계를 재설정합니다.
User.model_rebuild()
UserCreate.model_rebuild()
UserRead.model_rebuild()
UserUpdate.model_rebuild()
Doctor.model_rebuild()
DoctorCreate.model_rebuild()
DoctorRead.model_rebuild()
DoctorUpdate.model_rebuild()
CalendarEvent.model_rebuild()
CalendarEventRead.model_rebuild()
CalendarEventCreate.model_rebuild()
CalendarEventUpdate.model_rebuild()
DoctorNote.model_rebuild()
DoctorNoteCreate.model_rebuild()
DoctorNoteRead.model_rebuild()
DoctorNoteUpdate.model_rebuild()
# DoctorUserViewSetting 모델 그룹
DoctorUserViewSetting.model_rebuild()
DoctorUserViewSettingCreate.model_rebuild()
DoctorUserViewSettingRead.model_rebuild()
DoctorUserViewSettingUpdate.model_rebuild()

# UserDoctorAccess 모델 그룹
UserDoctorAccess.model_rebuild()
UserDoctorAccessCreate.model_rebuild()
UserDoctorAccessRead.model_rebuild()
UserDoctorAccessUpdate.model_rebuild()

# VoiceInformation 모델 그룹
VoiceInformation.model_rebuild()
VoiceInformationCreate.model_rebuild()
VoiceInformationRead.model_rebuild()
VoiceInformationUpdate.model_rebuild()

print("--- All separated model files initialized and rebuilt successfully. ---")
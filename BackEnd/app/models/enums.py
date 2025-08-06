import enum

# Role 필드를 Enum으로 정의하여 실수를 방지하고 코드 가독성을 높입니다.
class UserRoleEnum(str, enum.Enum):
    DOCTOR = "doctor"
    PATIENT = "patient"
    ADMIN = "admin"

class GenderEnum(str, enum.Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"

class ConnectionStatusEnum(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TERMINATED = "terminated"

class RecordingTypeEnum(str, enum.Enum):
    none_ = "None"
    voice_ah = "voice_ah"
    voice_sentence = "voice_sentence"

class AdvTrainingProgressEnum(str, enum.Enum):
    level1 = "level 1"
    level2 = "level 2"
    level3 = "level 3"
    level4 = "level 4"
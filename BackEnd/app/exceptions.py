class DuplicateIdError(Exception):
    def __init__(self, message="ID is already in use."):
        self.message = message
        super().__init__(self.message)

class LicenseVerificationError(Exception):
    def __init__(self, message="License verification failed."):
        self.message = message
        super().__init__(self.message)

class InvalidCredentialsError(Exception):
    def __init__(self, message="Could not validate credentials."):
        self.message = message
        super().__init__(self.message)

class PermissionDeniedError(Exception):
    def __init__(self, message="Permission denied."):
        self.message = message
        super().__init__(self.message)

class BadRequestError(Exception):
    def __init__(self, message="Bad request."):
        self.message = message
        super().__init__(self.message)
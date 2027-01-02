import re

class InvalidApplicationError(Exception):
    pass


VALID_STATUSES = {"applied", "oa", "interview", "rejected", "offer"}

class Application:
    @staticmethod
    def _clean_str(value: object, field_name: str) -> str:
        if not isinstance(value, str):
            raise InvalidApplicationError(f"{field_name} must be a string")
        return " ".join(value.split()).lower()


    def __init__(self, company: str, role: str, status: str = "applied", notes: str = ""):
        
        cleaned_company = self._clean_str(company, "company")
        cleaned_role = self._clean_str(role, "role")
        cleaned_status = self._clean_str(status, "status")

        if not (1 <= len(cleaned_company) <= 100):
            raise InvalidApplicationError("company must be 1-100 characters")
        self.company = cleaned_company
        
        if not (1 <= len(cleaned_role) <= 100):
            raise InvalidApplicationError("role must be 1-100 characters")
        if not re.fullmatch(r"[\w :,/&()+#-]+", cleaned_role):
            raise InvalidApplicationError("role contains invalid symbols other than ('/', '&', '(', ')', '+', '#', '-', ':', ',')")
        self.role = cleaned_role

        if cleaned_status not in VALID_STATUSES:
            raise InvalidApplicationError("invalid status")
        self.status = cleaned_status

        if not isinstance(notes, str):
            raise InvalidApplicationError("notes must be a string")
        cleaned_notes = notes.strip()
        if len(cleaned_notes) > 1000:
            raise InvalidApplicationError("notes must be at most 1000 characters")
        self.notes = cleaned_notes

    def to_dict(self) -> dict:
        return {
            "company": self.company,
            "role": self.role,
            "status": self.status,
            "notes": self.notes
        }        
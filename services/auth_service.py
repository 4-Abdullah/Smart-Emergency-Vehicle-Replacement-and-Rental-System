from email_validator import validate_email, EmailNotValidError
from sqlalchemy.exc import IntegrityError
from auth.password import hash_password, verify_password
from repositories.user_repository import UserRepository

class AuthService:
    def __init__(self):
        self.users = UserRepository()

    def register(self, full_name, email, password, phone="", role="customer"):
        name = (full_name or "").strip()
        if len(name) < 2 or len(name) > 120:
            raise ValueError("Enter a name between 2 and 120 characters.")
        try:
            normalized_email = validate_email(email, check_deliverability=False).normalized.lower()
        except (EmailNotValidError, TypeError):
            raise ValueError("Enter a valid email address.")
        if role not in ("customer", "provider"):
            raise ValueError("Invalid registration role.")
        if len(password) < 10:
            raise ValueError("Password must contain at least 10 characters.")
        if self.users.get_by_email(normalized_email):
            raise ValueError("An account with this email already exists.")
        try:
            return self.users.create(full_name=name, email=normalized_email,
                phone=(phone or "").strip() or None, password_hash=hash_password(password),
                role=role, is_active=True)
        except IntegrityError:
            raise ValueError("An account with this email already exists.")

    def login(self, email, password):
        user = self.users.get_by_email((email or "").strip().lower())
        if user is None or not user.is_active or not verify_password(user.password_hash, password):
            return None
        return user

    def get_user(self, user_id):
        return self.users.get_by_id(user_id)

    def update_profile(self, user_id, full_name, phone):
        name = (full_name or "").strip()
        if len(name) < 2 or len(name) > 120:
            raise ValueError("Enter a name between 2 and 120 characters.")
        return self.users.update_profile(user_id, name, phone)

from sqlalchemy import select
from db.session import SessionLocal
from models.user import User

class UserRepository:
    def create(self, **values):
        with SessionLocal() as session:
            user = User(**values)
            session.add(user)
            session.commit()
            session.refresh(user)
            session.expunge(user)
            return user

    def get_by_email(self, email):
        with SessionLocal() as session:
            return session.scalar(select(User).where(User.email == email.lower().strip()))

    def get_by_id(self, user_id):
        with SessionLocal() as session:
            user = session.get(User, user_id)
            if user:
                session.expunge(user)
            return user

    def update_profile(self, user_id, full_name, phone):
        with SessionLocal() as session:
            user = session.get(User, user_id)
            if user is None:
                return None
            user.full_name, user.phone = full_name.strip(), (phone or "").strip() or None
            session.commit()
            session.refresh(user)
            session.expunge(user)
            return user

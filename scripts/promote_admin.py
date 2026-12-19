"""Promote an existing account to admin from a trusted terminal."""
from sqlalchemy import select
from db.session import SessionLocal
from models.user import User

def main():
    email = input("Existing account email: ").strip().lower()
    if input("Type PROMOTE to grant admin access: ").strip() != "PROMOTE":
        print("Cancelled.")
        return
    with SessionLocal() as session:
        user = session.scalar(select(User).where(User.email == email))
        if user is None:
            print("No account found for that email.")
            return
        user.role = "admin"
        session.commit()
        print(f"Admin role granted to {user.email}.")

if __name__ == "__main__":
    main()

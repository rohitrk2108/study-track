"""CLI utility for StudyTrack owner role management."""

import argparse
import sys

from app.database import Base, SessionLocal, engine, ensure_schema_updates
from app.models import User


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage StudyTrack owner access")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--list", action="store_true", help="List all registered users and their roles")
    group.add_argument("--promote", metavar="EMAIL", help="Promote user by email to owner")
    group.add_argument("--demote", metavar="EMAIL", help="Demote user by email to student")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    ensure_schema_updates()

    db = SessionLocal()
    try:
        if args.list:
            users = db.query(User).order_by(User.id.asc()).all()
            if not users:
                print("No users registered.")
                return 0
            for u in users:
                print(f"#{u.id}\t{u.role}\t{u.email}\t{u.name}")
            return 0

        email = (args.promote or args.demote).strip().lower()
        user = db.query(User).filter(User.email == email).first()
        if not user:
            print(f"User not found: {email}", file=sys.stderr)
            return 1

        new_role = "owner" if args.promote else "student"
        user.role = new_role
        db.commit()
        print(f"Updated {user.email} -> role={new_role}")
        return 0
    finally:
        db.close()


if __name__ == "__main__":
    raise SystemExit(main())

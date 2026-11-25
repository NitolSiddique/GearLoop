"""Create demo accounts and sample data.  Run:  python -m app.seed

Passwords come from the environment (SEED_ADMIN_PASSWORD, SEED_USER_PASSWORD) and are
never stored in the repository. The script is safe to run more than once.
"""
import os
import sys
from datetime import timedelta
from decimal import Decimal

from sqlmodel import Session, select

from app.auth.schemas import validate_password_strength
from app.categories.models import Category
from app.common import today_shop, utcnow
from app.database import create_db_and_tables, engine
from app.gear.models import GearItem
from app.groups.models import Group, GroupMember
from app.rentals.models import Rental, RentalItem
from app.security import hash_password
from app.users.models import User

import main  # noqa: F401  (registers all models)

DEMO_USERS = [
    ("admin1@gearloop-demo.com", "Admin One", "ADMIN", "SEED_ADMIN_PASSWORD"),
    ("admin2@gearloop-demo.com", "Admin Two", "ADMIN", "SEED_ADMIN_PASSWORD"),
    ("user1@gearloop-demo.com", "User One", "USER", "SEED_USER_PASSWORD"),
    ("user2@gearloop-demo.com", "User Two", "USER", "SEED_USER_PASSWORD"),
    ("user3@gearloop-demo.com", "User Three", "USER", "SEED_USER_PASSWORD"),
]

CATEGORIES = [
    ("Camping", "Tents, sleeping bags and camp gear"),
    ("Cycling", "Road, mountain and city bikes"),
    ("Water Sports", "Kayaks, paddles and life jackets"),
    ("Hiking", "Backpacks, poles and trekking gear"),
    ("Team Sports", "Football, cricket and other kits"),
]


# (category, name, size/model, daily rate, deposit, condition)
GEAR = [
    ("Camping", "4-Person Dome Tent", "Coleman Sundome", "12.00", "40.00", "GOOD"),
    ("Camping", "2-Person Backpacking Tent", "Naturehike Cloud Up", "9.00", "30.00", "NEW"),
    ("Camping", "Sleeping Bag -5C", "Mummy, regular", "5.00", "15.00", "GOOD"),
    ("Cycling", "Mountain Bike", "Trek Marlin 5, size M", "15.00", "60.00", "GOOD"),
    ("Cycling", "City Bike", "Giant Escape, size L", "10.00", "40.00", "FAIR"),
    ("Water Sports", "Single Kayak", "Intex Challenger K1", "18.00", "50.00", "GOOD"),
    ("Water Sports", "Life Jacket", "Adult, size M", "3.00", "10.00", "GOOD"),
    ("Hiking", "Hiking Backpack 60L", "Osprey Atmos", "8.00", "25.00", "GOOD"),
    ("Hiking", "Trekking Poles (pair)", "Carbon, adjustable", "4.00", "15.00", "NEW"),
    ("Team Sports", "Football Kit", "Size 5 ball + cones", "6.00", "20.00", "GOOD"),
    ("Team Sports", "Cricket Kit", "Bat, ball, stumps", "7.00", "25.00", "FAIR"),
    ("Camping", "Camp Stove", "Gas, 2 burner", "5.00", "20.00", "MAINTENANCE"),
]


def _seed_gear(session: Session) -> dict[str, GearItem]:
    if session.exec(select(GearItem)).first():
        return {g.name: g for g in session.exec(select(GearItem)).all()}
    cats = {c.name: c.id for c in session.exec(select(Category)).all()}
    items = {}
    for cat, name, size, rate, deposit, cond in GEAR:
        item = GearItem(category_id=cats[cat], name=name, size_model=size,
                        daily_rate=Decimal(rate), deposit_amount=Decimal(deposit), condition=cond,
                        status="MAINTENANCE" if cond == "MAINTENANCE" else "AVAILABLE")
        if cond == "MAINTENANCE":
            item.condition = "FAIR"
        session.add(item)
        items[name] = item
    session.flush()
    return items


def _rental(session, gear, owner, names, start, end, status, group_id=None, **extra):
    days = (end - start).days + 1
    picked = [gear[n] for n in names]
    rental = Rental(owner_id=owner.id, group_id=group_id, start_date=start, end_date=end,
                    status=status, total_cost=sum((g.daily_rate for g in picked), Decimal(0)) * days,
                    total_deposit=sum((g.deposit_amount for g in picked), Decimal(0)), **extra)
    session.add(rental)
    session.flush()
    for g in picked:
        session.add(RentalItem(rental_id=rental.id, gear_item_id=g.id,
                               daily_rate_snapshot=g.daily_rate, deposit_snapshot=g.deposit_amount))
    return rental


def _seed_group_and_rentals(session: Session, gear: dict[str, GearItem]) -> None:
    if session.exec(select(Group)).first():
        return
    by_email = {u.email: u for u in session.exec(select(User)).all()}
    u1, u2, u3 = (by_email[f"user{i}@gearloop-demo.com"] for i in (1, 2, 3))
    group = Group(name="Himalaya Trek Crew", description="Weekend trek with friends", owner_id=u1.id)
    session.add(group)
    session.flush()
    # Mixed permissions: user2 may create + update, user3 may only assign.
    session.add(GroupMember(group_id=group.id, user_id=u2.id, can_create=True, can_update=True))
    session.add(GroupMember(group_id=group.id, user_id=u3.id, can_assign=True))

    today = today_shop()
    d = timedelta
    _rental(session, gear, u1, ["Mountain Bike"], today + d(days=5), today + d(days=7), "PENDING")
    _rental(session, gear, u2, ["Single Kayak", "Life Jacket"], today + d(days=3), today + d(days=4),
            "APPROVED")
    _rental(session, gear, u3, ["City Bike"], today - d(days=9), today - d(days=3), "ISSUED",
            deposit_received=True, issue_notes="Good condition", issued_at=utcnow() - d(days=9))
    _rental(session, gear, u1, ["Football Kit"], today - d(days=20), today - d(days=18), "RETURNED",
            returned_at=utcnow() - d(days=18))
    _rental(session, gear, u2, ["Cricket Kit"], today + d(days=10), today + d(days=11), "REJECTED",
            rejection_reason="Kit is reserved for a school event")
    _rental(session, gear, u2, ["4-Person Dome Tent", "Hiking Backpack 60L"],
            today + d(days=14 - 4), today + d(days=14 - 1), "PENDING", group_id=group.id)


def _password(env_name: str) -> str:
    value = os.getenv(env_name, "")
    if not value:
        sys.exit(f"Set {env_name} in your environment before seeding.")
    validate_password_strength(value)
    return value


def run() -> None:
    create_db_and_tables()
    with Session(engine) as session:
        for email, name, role, env_name in DEMO_USERS:
            if session.exec(select(User).where(User.email == email)).first():
                continue
            session.add(User(full_name=name, email=email, role=role,
                             password_hash=hash_password(_password(env_name))))
        for name, description in CATEGORIES:
            if not session.exec(select(Category).where(Category.name == name)).first():
                session.add(Category(name=name, description=description))
        session.flush()
        _seed_group_and_rentals(session, _seed_gear(session))
        session.commit()
    print("Seed complete.")


if __name__ == "__main__":
    run()

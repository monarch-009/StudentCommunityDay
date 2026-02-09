"""User domain/session model for the rebuilt CRUD app.

Notes:
- Keep secrets (password hashes, tokens) out of this object; load them ad hoc.
- Designed to round-trip to Mongo cleanly while remaining Flask-Login friendly.
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from flask_login import UserMixin


VALID_STATUSES = {"active", "pending", "suspended", "deleted"}
ROLE_ACCESS = {
    "admin": 2,
    "volunteer": 1,
    "attendee": 0
}


@dataclass
class User(UserMixin):
    registration: str
    email: str
    first_name: str
    last_name: str
    number: str
    company: str
    role: str  # e.g., "admin", "manager", "volunteer", "user", "billing"
    access: int  # numeric ladder for quick checks
    uid: str  # external auth provider id
    status: str = "active"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: Dict[str, Any] = field(default_factory=dict)
    tokens: List[str] = field(default_factory=list)  # device/web push tokens (ids only)

    @property
    def id(self) -> str:  # type: ignore[override]
        return self.registration

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}".strip()

    def has_access(self, minimum: int) -> bool:
        return self.access >= minimum

    @property
    def is_admin(self) -> bool:
        return self.access >= ROLE_ACCESS["admin"]

    @property
    def is_volunteer(self) -> bool:
        return self.access >= ROLE_ACCESS["volunteer"]
    
    @property
    def is_attendee(self) -> bool:
        return self.access >= ROLE_ACCESS["attendee"]

    @classmethod
    def new(
        cls,
        *,
        registration: str,
        email: str,
        first_name: str,
        last_name: str,
        number: str,
        company: str,
        role: str,
        access: Optional[int] = None,
        uid: str,
        status: str = "active",
        metadata: Optional[Dict[str, Any]] = None,
    ) -> "User":
        email_normalized = email.strip().lower()
        status_normalized = status.lower().strip() or "active"
        if status_normalized not in VALID_STATUSES:
            raise ValueError(f"Invalid status '{status}'. Allowed: {sorted(VALID_STATUSES)}")

        role_clean = role.strip().lower()
        resolved_access = int(access) if access is not None else ROLE_ACCESS.get(role_clean, ROLE_ACCESS["attendee"])

        return cls(
            registration=str(registration),
            email=email_normalized,
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            number=str(number).strip(),
            company=company.strip(),
            role=role_clean,
            access=resolved_access,
            uid=str(uid),
            status=status_normalized,
            metadata=metadata or {},
        )

    @classmethod
    def from_record(cls, record: Dict[str, Any]) -> "User":
        required = [
            "registration",
            "email",
            "first_name",
            "last_name",
            "number",
            "company",
            "role",
            "access",
            "uid",
        ]
        missing = [key for key in required if key not in record]
        if missing:
            raise ValueError(f"User record missing fields: {', '.join(missing)}")

        status = record.get("status", "active").lower().strip()
        created_at = cls._parse_dt(record.get("created_at"))
        updated_at = cls._parse_dt(record.get("updated_at"))

        role_clean = str(record["role"]).lower()
        resolved_access = int(record.get("access")) if record.get("access") is not None else ROLE_ACCESS.get(role_clean, ROLE_ACCESS["attendee"])

        return cls(
            registration=str(record["registration"]),
            email=str(record["email"]).lower(),
            first_name=str(record["first_name"]),
            last_name=str(record["last_name"]),
            number=str(record["number"]),
            company=str(record["company"]),
            role=role_clean,
            access=resolved_access,
            uid=str(record["uid"]),
            status=status if status in VALID_STATUSES else "active",
            created_at=created_at,
            updated_at=updated_at,
            metadata=record.get("metadata", {}) or {},
            tokens=record.get("tokens", []) or [],
        )

    def to_record(self) -> Dict[str, Any]:
        """Serialize for Mongo writes (no secrets)."""
        return {
            "registration": self.registration,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "number": self.number,
            "company": self.company,
            "role": self.role,
            "access": self.access,
            "uid": self.uid,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": datetime.now(timezone.utc),
            "metadata": self.metadata,
            "tokens": self.tokens,
        }

    def to_public_dict(self) -> Dict[str, Any]:
        return {
            "registration": self.registration,
            "email": self.email,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "full_name": self.full_name,
            "number": self.number,
            "company": self.company,
            "role": self.role,
            "access": self.access,
            "status": self.status,
            "uid": self.uid,
        }

    @staticmethod
    def _parse_dt(value: Any) -> datetime:
        if isinstance(value, datetime):
            return value.astimezone(timezone.utc)
        try:
            return datetime.fromisoformat(str(value)).astimezone(timezone.utc)
        except Exception:
            return datetime.now(timezone.utc)

    def __repr__(self) -> str:
        return (
            "User(registration={reg}, email={email}, role={role}, access={access}, status={status})"
        ).format(
            reg=self.registration,
            email=self.email,
            role=self.role,
            access=self.access,
            status=self.status,
        )
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional
from ..models.contact import ContactRequest


class ContactRepository:
    def __init__(self):
        self.storage_path = Path("data/storage/contacts.json")
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        if self.storage_path.exists():
            with open(self.storage_path, "r") as f:
                self.contacts = json.load(f)
        else:
            self.contacts = []

    def _save(self):
        with open(self.storage_path, "w") as f:
            json.dump(self.contacts, f, indent=2, ensure_ascii=False)

    def save_contact(self, contact: ContactRequest, ai_analysis: Optional[dict] = None) -> str:
        contact_id = str(uuid.uuid4())
        entry = {
            "id": contact_id,
            "name": contact.name,
            "phone": contact.phone,
            "email": contact.email,
            "comment": contact.comment,
            "created_at": datetime.utcnow().isoformat(),
            "ai_analysis": ai_analysis,
        }
        self.contacts.append(entry)
        self._save()
        return contact_id

    def get_contacts(self) -> List[dict]:
        return self.contacts

    def get_contact_by_id(self, contact_id: str) -> Optional[dict]:
        for contact in self.contacts:
            if contact["id"] == contact_id:
                return contact
        return None

    def get_stats(self) -> dict:
        return {
            "total_contacts": len(self.contacts),
            "contacts_today": sum(
                1 for c in self.contacts
                if c["created_at"][:10] == datetime.utcnow().strftime("%Y-%m-%d")
            ),
        }


contact_repository = ContactRepository()

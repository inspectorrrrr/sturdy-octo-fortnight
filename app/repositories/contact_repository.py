import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict
from ..models.contact import ContactRequest, AIAnalysis


class ContactRepository:
    def __init__(self):
        self.storage_path = Path("data/storage/contacts.json")
        self.metrics_path = Path("data/storage/metrics.json")
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        if self.storage_path.exists():
            with open(self.storage_path, "r", encoding="utf-8") as f:
                self.contacts = json.load(f)
        else:
            self.contacts = []

        if self.metrics_path.exists():
            with open(self.metrics_path, "r", encoding="utf-8") as f:
                self.metrics = json.load(f)
        else:
            self.metrics = {
                "total_requests": 0,
                "today_date": "",
                "requests_today": 0,
                "sentiment_breakdown": {},
                "category_breakdown": {},
            }

    def _save_contacts(self):
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self.contacts, f, indent=2, ensure_ascii=False)

    def _save_metrics(self):
        with open(self.metrics_path, "w", encoding="utf-8") as f:
            json.dump(self.metrics, f, indent=2, ensure_ascii=False)

    def save_contact(self, contact: ContactRequest, analysis: AIAnalysis) -> str:
        contact_id = str(uuid.uuid4())
        entry = {
            "id": contact_id,
            "name": contact.name,
            "phone": contact.phone,
            "email": contact.email,
            "comment": contact.comment,
            "created_at": datetime.utcnow().isoformat(),
            "analysis": {
                "sentiment": analysis.sentiment,
                "category": analysis.category,
                "confidence": analysis.confidence,
            },
        }
        self.contacts.append(entry)
        self._save_contacts()

        today = datetime.utcnow().strftime("%Y-%m-%d")
        if self.metrics["today_date"] != today:
            self.metrics["today_date"] = today
            self.metrics["requests_today"] = 0

        self.metrics["total_requests"] += 1
        self.metrics["requests_today"] += 1
        sb = self.metrics["sentiment_breakdown"]
        cb = self.metrics["category_breakdown"]
        sb[analysis.sentiment] = sb.get(analysis.sentiment, 0) + 1
        cb[analysis.category] = cb.get(analysis.category, 0) + 1
        self._save_metrics()

        return contact_id

    def get_contacts(self) -> List[dict]:
        return self.contacts

    def get_contact_by_id(self, contact_id: str) -> Optional[dict]:
        for contact in self.contacts:
            if contact["id"] == contact_id:
                return contact
        return None

    def get_metrics(self) -> Dict:
        today = datetime.utcnow().strftime("%Y-%m-%d")
        requests_today = self.metrics["requests_today"]
        if self.metrics["today_date"] != today:
            requests_today = 0
        return {
            "total_requests": self.metrics["total_requests"],
            "requests_today": requests_today,
            "sentiment_breakdown": self.metrics["sentiment_breakdown"],
            "category_breakdown": self.metrics["category_breakdown"],
        }


contact_repository = ContactRepository()

"""Core rules: clean, validate, classify, then store."""
import hashlib
import re
from difflib import SequenceMatcher

EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")

def clean(data):
    """Normalise input so 'A@X.com ' and 'a@x.com' count as the same."""
    def text(key):
        value = data.get(key)
        return value.strip() if isinstance(value, str) else ""
    phone = re.sub(r"\D", "", text("phone"))
    # Drop the Indian country code or leading zero
    if (len(phone) == 12 and phone.startswith("91")) or (len(phone) == 11 and phone.startswith("0")):
        phone = phone[-10:]
    return {"name": " ".join(text("name").split()).title(),
            "email": text("email").lower(),
            "phone": phone}

def validate(r):
    errors = []
    if len(r["name"]) < 2:
        errors.append("name is too short")
    if not EMAIL.match(r["email"]):
        errors.append("email is invalid")
    if not 10 <= len(r["phone"]) <= 15:
        errors.append("phone must have 10 to 15 digits")
    return errors

def key(kind, value):
    return f"{kind}#{hashlib.sha256(value.encode()).hexdigest()}"

def process(data, store):
    if not isinstance(data, dict):
        return {"status": "invalid", "errors": ["send a JSON object"]}
    record = clean(data)
    errors = validate(record)
    if errors:
        return {"status": "invalid", "errors": errors}

    keys = [key("EMAIL", record["email"]), key("PHONE", record["phone"])]
    if any(store.exists(k) for k in keys):
        return {"status": "redundant", "reason": "email or phone already stored"}

    # Similar name only: may be a different person (a possible false positive)
    if data.get("confirm") is not True:
        for name in store.names():
            if SequenceMatcher(None, name.lower(), record["name"].lower()).ratio() >= 0.9:
                return {"status": "review", "reason": f"name is similar to '{name}'. "
                        "Resend with \"confirm\": true if this is a new person."}

    if not store.add(record, keys):
        return {"status": "redundant", "reason": "email or phone already stored"}
    return {"status": "unique", "record": record}

class MemoryStore:
    """Stand-in database for local testing."""
    def __init__(self):
        self.items = {}
    def exists(self, k):
        return k in self.items
    def names(self):
        return [v["name"] for k, v in self.items.items() if k.startswith("EMAIL#")]
    def add(self, record, keys):
        if any(k in self.items for k in keys):
            return False
        for k in keys:
            self.items[k] = record
        return True

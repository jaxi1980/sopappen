"""Uppdatera private.enc. Användning:
VAPID_PRIVATE_KEY=... python seal.py '<json med address och subscriptions>'
"""
import json, sys
from push import fernet, SEALED
data = json.loads(sys.argv[1])
SEALED.write_bytes(fernet().encrypt(json.dumps(data, ensure_ascii=False).encode()))
print("Sparat", len(data.get("subscriptions", [])), "prenumerationer")

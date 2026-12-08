"""Sopappen: hämtar schemat från SVOA, sparar docs/schedule.json och
skickar web push kl 19 (svensk tid) kvällen före hämtning.

Enda GitHub-hemligheten är VAPID_PRIVATE_KEY. Adress och telefonernas
push-prenumerationer ligger krypterade i private.enc (se seal.py), med en
nyckel som härleds ur VAPID_PRIVATE_KEY.
"""
import base64, hashlib, json, os, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Europe/Stockholm")
SVOA = "https://www.stockholmvattenochavfall.se/villa-och-radhus/avfallstjanster/nar-kommer-sopbilen/Search?address="
ROOT = Path(__file__).parent
OUT = ROOT / "docs" / "schedule.json"
SEALED = ROOT / "private.enc"


def fernet():
    from cryptography.fernet import Fernet
    seed = ("sopappen:" + os.environ["VAPID_PRIVATE_KEY"]).encode()
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(seed).digest()))


def load_private():
    return json.loads(fernet().decrypt(SEALED.read_bytes()))
LABELS = [("restavfall", "Restavfall och matavfall"), ("papper", "Kartong/papper och plast"), ("glas", "Glas och metall")]


def label(group):
    g = group.lower()
    return next((t for k, t in LABELS if k in g), group)


def fetch_schedule(address):
    req = urllib.request.Request(SVOA + urllib.parse.quote(address),
                                 headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return [{"label": label(x["group"]), "date": x["executionDate"],
                 "frequency": x.get("fetchFrequency", ""), "weekday": x.get("weekday", "")}
                for x in json.load(r)]


def message_for(schedule, now):
    tomorrow = (now + timedelta(days=1)).date().isoformat()
    items = [x["label"].lower() for x in schedule if x["date"] == tomorrow]
    if not items:
        return None
    return "I morgon hämtas " + " samt ".join(items) + ". Ställ ut kärlen i kväll!"


def send_push(text, subs):
    from pywebpush import webpush, WebPushException
    payload = json.dumps({"title": "Sopor i morgon", "body": text})
    for sub in subs:
        try:
            webpush(sub, payload, vapid_private_key=os.environ["VAPID_PRIVATE_KEY"],
                    vapid_claims={"sub": "mailto:sopappen@example.invalid"}, ttl=6 * 3600)
            print("Skickat till", sub["endpoint"][:40])
        except WebPushException as e:
            print("Misslyckades:", e, file=sys.stderr)


def main():
    now = datetime.now(TZ)
    private = load_private()
    schedule = fetch_schedule(private["address"])
    old = json.loads(OUT.read_text()).get("items") if OUT.exists() else None
    if old != schedule:  # skriv bara vid ändring, så att repot inte får en commit per kväll
        OUT.write_text(json.dumps({"updated": now.date().isoformat(), "items": schedule},
                                  ensure_ascii=False, indent=1) + "\n")
    # Jobbet startar 17 och 18 UTC; bara körningen som landar kl 19 svensk tid skickar.
    if os.environ.get("FORCE") == "1":
        text = message_for(schedule, now) or "Testnotis från Sopappen."
    elif now.hour == 19:
        text = message_for(schedule, now)
    else:
        print(f"Kl {now:%H:%M} i Stockholm, ingen notis.")
        return
    if text:
        print(text)
        if os.environ.get("DRY_RUN") != "1":
            send_push(text, private.get("subscriptions", []))
    else:
        print("Ingen hämtning i morgon.")


if __name__ == "__main__":
    main()

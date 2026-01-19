import os
import django
import time
import requests
import random
import json

from dotenv import load_dotenv  # <-- new import

# Load .env variables
load_dotenv()

THREAD_DOMAIN = os.getenv("THREAD_DOMAIN")
BASE_URL = os.getenv("BASE_THREAD_URL")
COOKIES_FILE = os.getenv("COOKIES_FILE")
TOTAL_PAGES = int(os.getenv("TOTAL_PAGES", 808))


with open(COOKIES_FILE, "r", encoding="utf-8") as f:
    raw_cookies = json.load(f)

cookies = {c["name"]: c["value"] for c in raw_cookies}
session = requests.Session()
session.cookies.update(cookies)

session.headers.update({
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    ),
    "Referer": THREAD_DOMAIN,
    "Accept": "application/json, text/plain, */*",
})

print(session.cookies.get_dict())

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "thread_tracker.settings")
django.setup()

from data_item.models import Thread, Prefix, Tag, Screen


for page in range(TOTAL_PAGES, 0, -1):
    params = {
        "cmd": "list",
        "cat": "games",
        "page": page,
        "sort": "date",
        "_": int(time.time() * 1000)
    }

    response = session.get(BASE_URL, params=params, timeout=20)

    try:
        data = response.json()
    except ValueError:
        print("Invalid JSON")
        continue

    for item in data["msg"]["data"]:
        thread_obj, _ = Thread.objects.update_or_create(
            thread_id=item["thread_id"],
            defaults={
                "title": item["title"],
                "creator": item["creator"],
                "version": item.get("version"),
                "views": item["views"],
                "likes": item["likes"],
                "rating": item["rating"],
                "cover": item["cover"],
                "date": item["date"],
                "ts": item["ts"],
                "watched": item.get("watched", False),
                "ignored": item.get("ignored", False),
                "new": item.get("new", True),
            }
        )

        tag_objs = []
        for t in item.get("tags", []):
            tag, _ = Tag.objects.get_or_create(tag_id=t)
            tag_objs.append(tag)

        thread_obj.tags.set(tag_objs)

        prefix_objs = []
        for p in item.get("prefixes", []):
            prefix, _ = Prefix.objects.get_or_create(prefix_id=p)
            prefix_objs.append(prefix)

        thread_obj.prefixes.set(prefix_objs)

        thread_obj.screens.all().delete()
        Screen.objects.bulk_create(
            [Screen(thread=thread_obj, url=s) for s in item.get("screens", [])],
            ignore_conflicts=True
        )

    print(f"Page {page}/{TOTAL_PAGES} done")
    time.sleep(random.uniform(0.1, 0.3))

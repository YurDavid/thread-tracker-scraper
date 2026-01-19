import requests
from bs4 import BeautifulSoup
import json
import sys
import re
import os
import django



from dotenv import load_dotenv  # <-- new import

# Load .env variables
load_dotenv()

THREAD_DOMAIN = os.getenv("THREAD_DOMAIN")
BASE_URL = os.getenv("BASE_THREAD_URL")
COOKIES_FILE = os.getenv("COOKIES_FILE")
TOTAL_PAGES = int(os.getenv("TOTAL_PAGES", 808))


# Load cookies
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
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
})

print(session.cookies.get_dict())


os.environ.setdefault("DJANGO_SETTINGS_MODULE", "thread_tracker.settings")
django.setup()


from data_item.models import OS, Thread,Store,Language, Link, Genre

threads = Thread.objects.all()
print(threads)
for thread in threads:
    if thread.overview:
        continue

    print(thread.title, thread.thread_id, thread.id) #thread_id and id are different so dont panic

    url  = f'{THREAD_DOMAIN}threads/{thread.thread_id}/'

    response = session.get(url)
    soup = BeautifulSoup(response.text, "html.parser")

    genres_divs = soup.find_all("div", class_="bbCodeBlock-content")

    genres = None

    for div in genres_divs:
        text = div.get_text(separator=", ").strip()

        genre_match = re.findall(r"([\w\s\-/]+)", text)

        if genre_match:
            genres = genre_match

    # -------------------
    json_ld_tag = soup.find("script", type="application/ld+json")
    article_body = None
    if json_ld_tag:
        try:
            data = json.loads(json_ld_tag.string)
            article_body = data.get("articleBody", "").strip()
        except json.JSONDecodeError:
            article_body = None


    result = {
        "article_body": article_body,
    }



    # -------------------------
    # 1. Censored
    # -------------------------
    overview_match = re.search(
        r"^[^\n:]+:\n*(.+?)\n\n",
        article_body,
        re.DOTALL | re.MULTILINE
    )

    overview = overview_match.group(1)


    censored_match = re.search(r"Censored:\s*(Yes|No)", article_body, re.IGNORECASE)
    censored = censored_match.group(1) if censored_match else None

    # -------------------------
    # 2. OS
    # -------------------------
    os_match = re.search(r"OS:\s*([^\n]+)", article_body)
    os_list = [x.strip() for x in os_match.group(1).split(",")] if os_match else []

    # -------------------------
    # 3. Language
    # -------------------------
    lang_match = re.search(r"Language:\s*([^\n]+)", article_body)
    languages = [x.strip() for x in lang_match.group(1).split(",")] if lang_match else []

    # -------------------------
    # 4. Stores
    # -------------------------
    store_match = re.search(r"Store:\s*([^\n]+)", article_body)
    stores = [x.strip() for x in store_match.group(1).split(",")] if store_match else []

    # -------------------------
    # 5. Social/website links from Developer hint
    # -------------------------
    social_links = []

    # Get developer line
    dev_line_match = re.search(r"Developer:\s*(.+)", article_body)
    if dev_line_match:
        # Split words
        parts =  dev_line_match.group(1).replace('-', '').split()
        if len(parts) > 1:
            # Skip first part (developer name)
            link_names = parts[1:]
            
            # For each "link name", search in article body for real URLs

            social_links.extend(link_names)


    # -------------------------
    # Result
    # -------------------------
    result = {
        "overview": overview,
        "censored": censored,
        "os": os_list,
        "languages": languages,
        "stores": stores,
        "social_links": social_links,
        "genres": genres  # <- new
    }

    print(result)

    thread.overview = overview
    for lang in languages:
        lang_obj, created = Language.objects.get_or_create(title=lang)
        thread.language.add(lang_obj)  

    for item in os_list:
        os_obj, created = OS.objects.get_or_create(title=item)
        thread.os.add(os_obj)


    if censored == 'Yes':
        thread.censored = True

    if 'Patreon' in social_links:
        thread.has_patreon = True
    
    for link_text in social_links:
        a = soup.find('a', string=link_text)

        if a and a.get('href'):
            link_obj, created = Link.objects.get_or_create(url=a.get('href'))
            thread.links.add(link_obj)

    for store in stores:
        a = soup.find('a', string=store)

        if a and a.get('href'):
            store_obj, created = Store.objects.get_or_create(store_link=a.get('href'))
            thread.store.add(store_obj)

    for genre in genres:
        genre_obj, created = Genre.objects.get_or_create(title=genre)
        thread.genres.add(genre_obj)

    thread.save()
    


print('done')
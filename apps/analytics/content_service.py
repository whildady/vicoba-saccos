import os
import json
from django.conf import settings

CONTENT_FILE_PATH = os.path.join(settings.BASE_DIR, 'data', 'system_content.json')

DEFAULT_CONTENT = {
    "about": {
        "group_name": "Umoja ni Nguvu VICOBA & SACCOS",
        "registration_number": "TCDC/VICOBA/2024/0912",
        "established_year": "2021",
        "vision": "Kuwa kikundi kielelezo nchini Tanzania chenye ustawi imara wa kiuchumi na kijamii.",
        "mission": "Kukuza utamaduni wa kuweka akiba na hisa kwa nidhamu na kutoa mikopo nafuu yenye tija.",
        "history": "Kikundi kilianzishwa mwaka 2021 kwa ajili ya kusaidiana kujiinua kiuchumi na kijamii.",
        "core_values": [
            {"title": "Uaminifu & Uwazi", "desc": "Kila shilingi ya mwanachama inarekodiwa kwa uwazi wa 100%."},
            {"title": "Mshikamano", "desc": "Wanachama wanadhaminiana na kusaidiana wakati wa shida na maendeleo."}
        ],
        "system_version": "KobaFlow Smart VICOBA & SACCOS OS v2.0",
        "powered_by": "Python 3.14 & Django Core Financial Engine"
    },
    "rules": [],
    "support": {
        "contacts": {},
        "leaders": [],
        "faqs": []
    }
}


def get_system_content():
    """Load and return system content from persistent storage."""
    if not os.path.exists(CONTENT_FILE_PATH):
        os.makedirs(os.path.dirname(CONTENT_FILE_PATH), exist_ok=True)
        save_system_content(DEFAULT_CONTENT)
        return DEFAULT_CONTENT
    
    try:
        with open(CONTENT_FILE_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Error loading system content: {e}")
        return DEFAULT_CONTENT


def save_system_content(data):
    """Save updated system content to persistent storage."""
    os.makedirs(os.path.dirname(CONTENT_FILE_PATH), exist_ok=True)
    with open(CONTENT_FILE_PATH, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    return True


def is_user_admin(user):
    """Check if the given user has administrative rights to edit system content."""
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    if hasattr(user, 'vicoba_profile') and user.vicoba_profile:
        return user.vicoba_profile.role == 'CHAIRPERSON'
    return False

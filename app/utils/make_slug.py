import re
import unicodedata
import uuid


def make_slug(name:str)->str:
    name = unicodedata.normalize("NFKC", name).encode("ascii", "ignore").decode("ascii")

    name = name.lower()

    name = name.replace("&", " and ")

    name = re.sub(r"[^a-z0-9]+", "-", name)
    name = name.strip("-")
    name = name[:246]
    name = name.rstrip("-")

    name = name or "slug-name-demo"

    uuid_part = str(uuid.uuid4())[:8]
    return f"{name}-{uuid_part}"
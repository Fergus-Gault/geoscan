import re

_HTTPS_BASE_URL = re.compile(
    r'https://(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}',
    re.ASCII | re.IGNORECASE,
)


def is_valid_url(url: str) -> bool:
    if not isinstance(url, str) or not _HTTPS_BASE_URL.fullmatch(url):
        return False
    return True

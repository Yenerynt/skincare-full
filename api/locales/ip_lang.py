from fastapi import Request
import httpx

from .i18n import lang_from_country


def get_client_ip(request: Request) -> str | None:
    # Proxy arkasındaysan X-Forwarded-For'a bak
    x_forwarded_for = request.headers.get("x-forwarded-for")
    if x_forwarded_for:
        # "ip1, ip2, ..." -> ilk IP
        return x_forwarded_for.split(",")[0].strip()

    if request.client:
        return request.client.host

    return None


async def detect_lang_from_ip(request: Request) -> str:
    ip = get_client_ip(request)

    # Lokal geliştirme (localhost) ise direkt İngilizce olsun
    if not ip or ip.startswith("127.") or ip == "::1":
        return "en"

    try:
        # Ücretsiz public bir servis örneği (API key gerektirmeyen):
        # dokümantasyon: ip-api.com
        url = f"http://ip-api.com/json/{ip}?fields=countryCode,status,message"
        async with httpx.AsyncClient(timeout=2.0) as client:
            resp = await client.get(url)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("status") == "success":
                country_code = data.get("countryCode")
                return lang_from_country(country_code)
    except Exception:
        # Sessizce fallback
        pass

    return "en"

import os
from typing import Optional
from urllib.parse import urlparse, urlunparse

import httpx
from dotenv import load_dotenv

from app.schemas.spb_passport import SpbApiResponse, SpbPassportItem


load_dotenv()


class SpbApiClient:
    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or os.getenv("SPB_API_URL")

        if not self.base_url:
            raise ValueError("SPB_API_URL is not set")

    def normalize_url(self, url: str) -> str:
        """
        API иногда возвращает next-ссылку на data.gov.spb.ru.
        В Python на этом домене может возникать SSL CERTIFICATE_VERIFY_FAILED.
        Поэтому принудительно используем рабочий gateway-домен.
        """
        parsed = urlparse(url)

        if parsed.netloc == "data.gov.spb.ru":
            parsed = parsed._replace(netloc="spb-classif.gate.petersburg.ru")

        return urlunparse(parsed)

    def fetch_page(self, url: Optional[str] = None) -> SpbApiResponse:
        request_url = url or self.base_url
        request_url = self.normalize_url(request_url)

        headers = {
            "accept": "application/json",
            "User-Agent": "building-wear-service/0.1",
        }

        try:
            with httpx.Client(timeout=30.0, follow_redirects=True) as client:
                response = client.get(request_url, headers=headers)
                response.raise_for_status()
        except httpx.TimeoutException as exc:
            raise RuntimeError(f"Timeout while requesting SPB API: {request_url}") from exc
        except httpx.HTTPStatusError as exc:
            status_code = exc.response.status_code
            text = exc.response.text[:500]
            raise RuntimeError(
                f"SPB API returned HTTP {status_code}. Response: {text}"
            ) from exc
        except httpx.RequestError as exc:
            raise RuntimeError(f"Request error while requesting SPB API: {exc}") from exc

        data = response.json()
        page = SpbApiResponse.model_validate(data)

        if page.next:
            page.next = self.normalize_url(page.next)

        if page.previous:
            page.previous = self.normalize_url(page.previous)

        return page

    def fetch_first_page_items(self) -> list[SpbPassportItem]:
        page = self.fetch_page()
        return page.results

    def fetch_all_items(self, max_pages: int = 10) -> list[SpbPassportItem]:
        items: list[SpbPassportItem] = []

        current_url: Optional[str] = self.base_url
        page_number = 1

        while current_url and page_number <= max_pages:
            page = self.fetch_page(current_url)

            items.extend(page.results)

            print(
                f"Loaded page {page_number}: "
                f"{len(page.results)} records, total loaded: {len(items)}"
            )

            current_url = page.next
            page_number += 1

        return items
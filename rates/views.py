from decimal import Decimal

import requests
from django.http import JsonResponse
from django.utils import timezone
from django.views import View

from .models import RateRequest


API_URL = "https://www.cbr-xml-daily.ru/daily_json.js"
MIN_REQUEST_INTERVAL_SECONDS = 10  # минимальная пауза между запросами к внешнему API  # noqa


class GetCurrentUsdView(View):
    def get(self, request, *args, **kwargs):
        now = timezone.now()
        last_request = RateRequest.objects.first()
        error: str | None = None

        # Проверяем, можем ли использовать последний курс из БД
        if last_request and (now - last_request.requested_at).total_seconds() < MIN_REQUEST_INTERVAL_SECONDS:
            current = last_request
            from_cache = True
        else:
            # Пытаемся получить свежий курс из внешнего API
            try:
                rate = self.fetch_usd_rub()
                current = RateRequest.objects.create(rate=rate)
                from_cache = False
            except Exception as exc:  # noqa
                error = str(exc)
                # Если API упало, но в БД уже есть данные — отдаем кэш
                if last_request:
                    current = last_request
                    from_cache = True
                else:
                    # Ничего нет — честно падаем с 503
                    return JsonResponse(
                        {
                            "detail": "External API error and no cached data",
                            "error": error,
                        },
                        status=503,
                    )

        # Берем 10 последних запросов
        last_10 = RateRequest.objects.all()[:10]

        def serialize(obj: RateRequest) -> dict:
            return {
                "value": str(obj.rate),
                "timestamp": obj.requested_at.isoformat(),
            }

        data: dict = {
            "current_rate": serialize(current),
            "last_10_requests": [serialize(obj) for obj in last_10],
        }

        if from_cache:
            data["note"] = "Returned cached value (last external request less than 10 seconds ago)."

        if error:
            data["warning"] = "External API error occurred, returned cached value."
            data["error"] = error

        return JsonResponse(data)

    def fetch_usd_rub(self) -> Decimal:
        """
        Получаем курс 1 USD -> RUB из API ЦБ РФ.
        """
        response = requests.get(API_URL, timeout=5)
        response.raise_for_status()
        payload = response.json()
        value = payload["Valute"]["USD"]["Value"]  # например: 97.1234
        return Decimal(str(value))

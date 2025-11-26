from django.urls import path

from .views import GetCurrentUsdView

urlpatterns = [
    path("", GetCurrentUsdView.as_view(), name="get_current_usd"),
]

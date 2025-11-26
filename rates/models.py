from django.db import models


class RateRequest(models.Model):
    requested_at = models.DateTimeField(auto_now_add=True)
    rate = models.DecimalField(max_digits=10, decimal_places=4)

    class Meta:
        ordering = ("-requested_at",)

    def __str__(self) -> str:  # noqa
        return f"{self.requested_at}: {self.rate}"
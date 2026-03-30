import asyncio
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Slip
from .playwright_payment import run_payment


@receiver(post_save, sender=Slip)
def handle_slip_payment(sender, instance, created, **kwargs):
    # Only trigger when payment flag is ON and status is PENDING
    if not instance.is_payment_processing:
        return
    if instance.status != "PENDING":
        return

    try:
        # 🚨 blocking (acceptable for your current setup)
        asyncio.run(run_payment(instance))

        instance.status = "DONE"

    except Exception as e:
        instance.status = "ERROR"
        instance.reference = str(e)[:150]

    instance.is_payment_processing = False
    instance.save(update_fields=["status", "is_payment_processing", "reference"])
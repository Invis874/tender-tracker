from celery import Celery

from app.config import settings

celery_app = Celery(
    "tender_tracker", broker=settings.REDIS_URL, backend=settings.REDIS_URL
)


@celery_app.task
def send_status_notification(tender_id, old_status, new_status, changed_by):
    """Отправить уведомление об изменении статуса"""
    # Отправка email/telegram/slack
    print(
        f"📧 Notification: Tender {tender_id} changed from {old_status} to {new_status} by {changed_by}"
    )
    return True


@celery_app.task
def generate_tender_report(tender_id):
    """Сгенерировать отчет по тендеру в фоне"""
    # Генерация PDF/Excel
    print(f"📄 Generating report for tender {tender_id}")
    return {"report_url": f"/reports/{tender_id}.pdf"}

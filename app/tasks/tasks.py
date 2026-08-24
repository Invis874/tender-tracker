import logging

from app.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


@celery_app.task
def send_status_notification(
    tender_id: str, old_status: str, new_status: str, changed_by: str
):
    logger.info(
        f"📧 Sending notification: Tender {tender_id} changed from {old_status} to {new_status} by {changed_by}"
    )
    return {"status": "sent", "tender_id": tender_id}


@celery_app.task
def generate_tender_report(tender_id: str):
    logger.info(f"📄 Generating report for tender {tender_id}")
    return {"report_url": f"/reports/{tender_id}.pdf"}


@celery_app.task
def log_status_change(
    tender_id: str, old_status: str, new_status: str, changed_by: str
):
    logger.info(
        f"📝 Status change logged: {tender_id} {old_status}->{new_status} by {changed_by}"
    )
    return {"logged": True}

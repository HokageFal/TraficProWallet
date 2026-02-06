import time
from app.tasks.celery_app import celery_app

@celery_app.task(name="process_order_task")
def process_order_task(order_id: str, user_id: int):
    print(f"Processing order {order_id} for user {user_id}...")
    time.sleep(2)
    print(f"Order {order_id} processed successfully!")
    return {"status": "completed", "order_id": order_id}

import asyncio
import json
import sys
from aio_pika import connect_robust
from aio_pika.exceptions import AMQPConnectionError
from app.core.config import settings
from app.tasks.worker import process_order_task

async def consume_orders():
    max_retries = 10
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            print(f"Attempting to connect to RabbitMQ (attempt {attempt + 1}/{max_retries})...")
            connection = await connect_robust(
                settings.RABBITMQ_URL,
                timeout=30
            )
            break
        except (AMQPConnectionError, ConnectionError, OSError) as e:
            if attempt < max_retries - 1:
                print(f"Connection failed: {e}. Retrying in {retry_delay} seconds...")
                await asyncio.sleep(retry_delay)
            else:
                print(f"Failed to connect after {max_retries} attempts. Exiting.")
                sys.exit(1)
    
    async with connection:
        channel = await connection.channel()
        await channel.set_qos(prefetch_count=1)
        
        queue = await channel.declare_queue("new_orders", durable=True)
        
        print("Consumer started. Waiting for messages...")
        
        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process():
                    order_data = json.loads(message.body.decode())
                    print(f"Received order event: {order_data}")
                    
                    process_order_task.delay(
                        order_id=order_data.get("order_id"),
                        user_id=order_data.get("user_id")
                    )
                    
                    print(f"Dispatched Celery task for order {order_data.get('order_id')}")

if __name__ == "__main__":
    asyncio.run(consume_orders())

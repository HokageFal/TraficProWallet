import json
from aio_pika import connect_robust, Message, DeliveryMode
from app.core.config import settings

async def send_new_order_event(order_data: dict):
    connection = await connect_robust(settings.RABBITMQ_URL)
    
    async with connection:
        channel = await connection.channel()
        
        await channel.declare_queue("new_orders", durable=True)
        
        message = Message(
            body=json.dumps(order_data).encode(),
            delivery_mode=DeliveryMode.PERSISTENT
        )
        
        await channel.default_exchange.publish(
            message,
            routing_key="new_orders"
        )
        
        print(f"Sent new_order event: {order_data}")

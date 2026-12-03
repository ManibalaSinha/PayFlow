from datetime import datetime, timezone#to generate order’s creation timestamp in UTC.
from uuid import uuid4#generates a random UUID for uniquely identifying each order.

from app.core.kafka_topics import ORDER_CREATED#imports the Kafka topic name used for order-created events. Centralizing topic names prevents hardcoded, inconsistent values across the project.
from app.kafka.producer import publish_event#Imports the function responsible for publishing events to Kafka.
from app.repositories.order_repository import OrderRepository#Imports the repository class that performs database operations for orders.

class OrderService:#Defines the OrderService class. It contains the application’s order-related business logic and separates it from database and messaging implementation details.

    def __init__(self, db):#Defines the constructor, which runs whenever an OrderService instance is created. db is the database session or database connection.
        self.repository = OrderRepository(db)#Creates an OrderRepository using the database connection and stores it on the service. This allows the service methods to create, read, and update orders.

    def create_order(self, order_data: dict):#Defines method for creating an order. order_data is expected to be a dictionary containing the order details.
        order = {#Creates a dictionary representing the new order before saving it.
            "id": str(uuid4()),#Generates a UUID and converts it to a string so it can be stored and returned consistently.
            "symbol": order_data["symbol"].upper(),#Reads stock or instrument symbol and converts it to uppercase. This ensures values such as "aapl" and "AAPL" are stored consistently.
            "side": order_data["side"].upper(),#Converts the order side to uppercase, producing values such as "BUY" or "SELL".
            "quantity": order_data["quantity"],#Copies the requested quantity into the order record.
            "price": order_data["price"],#Copies requested price into the order record.
            "status": "PENDING",#Initializes the order as pending because it is newly created and has not yet been processed.
            "created_at": datetime.now(timezone.utc),#Records the order’s creation time using the current UTC date and time.
        }

        saved_order = self.repository.create(order)#Passes the order dictionary to the repository to persist it in the database. The returned saved object includes database-generated or normalized values.

        publish_event(#Publishes an event after successful database persistence.
            topic=ORDER_CREATED,#Uses the imported ORDER_CREATED Kafka topic.
            message={#Provides the event payload as a dictionary.
                "id": saved_order.id,#Adds the persisted order ID to the event.
                "symbol": saved_order.symbol,#Adds the normalized symbol to the event.
                "side": saved_order.side,#Adds the normalized order side to the event.
                "quantity": saved_order.quantity,#Adds the order quantity to the event.
                "price": float(saved_order.price),#Converts the database price representation to a Python float before publishing. This provides a straightforward numeric JSON-compatible value
                "status": saved_order.status,#Adds the order’s current status to the event.
            },
        )

        return saved_order#Returns the persisted order object to the caller.

    def get_order(self, order_id: str):#Defines a method that retrieves one order by its ID.
        return self.repository.get(order_id)#Delegates the database lookup to the repository and returns the result.

    def cancel_order(self, order_id: str):#Defines a method for cancelling an existing order.
        order = self.repository.get(order_id)#Retrieves the order identified by order_id.

        if not order:#Checks whether no order was found.
            raise ValueError("Order not found")#Raises an error to indicate that the requested order does not exist.

        if order.status != "PENDING":#Checks whether the order can be cancelled. Only pending orders are eligible.
            raise ValueError(#Raises a validation error if the order is not pending.
                f"Cannot cancel order with status {order.status}"
            )

        order.status = "CANCELLED"#Changes order status to indicate that it was cancelled.

        return self.repository.update(order)#Persists the updated order through the repository and returns the updated object.

    def modify_order(self, order_id: str, update_data: dict):#Defines a method for changing fields on an existing pending order.
        order = self.repository.get(order_id)#Looks up the order being modified.

        if not order:#Checks if the order does not exist.
            raise ValueError("Order not found")#Raises an error when the order cannot be found.

        if order.status != "PENDING":#Verifies that only pending orders can be modified.
            raise ValueError(#Raises a validation error for an order that is not pending.
                f"Cannot modify order with status {order.status}"
            )

        if "quantity" in update_data and update_data["quantity"] <= 0:
            raise ValueError("Quantity must be greater than zero")

        if "price" in update_data and update_data["price"] <= 0:
            raise ValueError("Price must be greater than zero")

        if "side" in update_data:
            side = update_data["side"].upper()

            if side not in {"BUY", "SELL"}:
                raise ValueError("Invalid order side")

            update_data["side"] = side

        for field, value in update_data.items():
            setattr(order, field, value)

        return self.repository.update(order)



    def validate_order(self, order_data):
        """
        Basic business validations.
        """

        if order_data["quantity"] <= 0:
            raise ValueError("Quantity must be greater than zero")

        if order_data["price"] <= 0:
            raise ValueError("Price must be greater than zero")

        if order_data["side"] not in ["BUY", "SELL"]:
            raise ValueError("Invalid order side")

        return True

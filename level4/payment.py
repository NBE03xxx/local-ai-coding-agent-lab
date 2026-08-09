class PaymentProcessor:
    def __init__(self, failing_customers=None):
        self.failing_customers = set(failing_customers or [])

    def charge(self, customer_id, amount):
        if customer_id in self.failing_customers:
            raise RuntimeError("payment failed")

        return {
            "status": "paid",
            "amount": amount,
        }

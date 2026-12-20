"""Send order notices."""


def send(order, email, sms):
    if order.channel == "email":
        return email.send(order.address, order.text)
    if order.channel == "sms":
        return sms.send(order.address, order.text)
    raise ValueError("unsupported channel")


def preview(order):
    if order.channel == "email":
        return "Email to " + order.address
    if order.channel == "sms":
        return "SMS to " + order.address
    raise ValueError("unsupported channel")


def submit(order, clients):
    return preview(order), send(order, clients.email, clients.sms)

"""Provider-neutral microservices architecture with an event bus."""
from cloudsketch import Diagram


def build():
    d = Diagram("Microservices with an Event Bus")

    clients = d.row([("Web App", "Browser"), ("Mobile App", "iOS, Android"), ("Partner Systems", "B2B API")],
                    x=130, y=0, gap=70, category="external")
    gateway = d.block("API Gateway", "Routing, Authentication, Rate Limits", 0, 130, 970, 62)
    services = d.row([("Catalogue Service", "Products, Search"), ("Order Service", "Checkout, Status"),
                      ("Payment Service", "Charges, Refunds"), ("Notification Service", "Email, Push")],
                     x=0, y=270, gap=70, category="compute")
    stores = d.row([("Catalogue Store", "Document Database"), ("Order Store", "Relational Database"),
                    ("Payment Store", "Relational Database")], x=0, y=400, gap=70, category="data")
    bus = d.block("Event Bus", "Order Placed, Payment Captured, Stock Changed", 0, 530, 970, 62,
                  category="integration")
    d.frame("Container Platform", services, level="cluster", pad=28)

    for client in clients:
        d.connect(client, gateway, flow="ingress")
    for service, store in zip(services, stores):
        d.arrow((service.center[0], gateway.y + gateway.h), service.top, flow="ingress")
        d.connect(service, store, flow="data")
        d.arrow(store.bottom, (store.center[0], bus.y), flow="async")
    d.arrow((services[3].center[0], gateway.y + gateway.h), services[3].top, flow="ingress")
    d.arrow((services[3].center[0], bus.y), services[3].bottom, label="Subscribes", flow="async")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("microservices.png")
    diagram.save_drawio("microservices.drawio")

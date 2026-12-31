"""A small event-driven application on Azure Container Apps."""
from cloudsketch import Diagram


def build():
    d = Diagram("Event-Driven Application", provider="azure")
    d.default_width = 12

    users = d.block("Users", "HTTPS 443", 0, 40, 170, 62, category="external")
    edge = d.service("cdn_waf", 250, 40, subtitle="Global Entry Point")
    app = d.service("containers", 500, 40, subtitle="API and Web App")
    database = d.service("nosql", 750, 16, h=110, subtitle="Application Data", shape="db")
    queue = d.service("queue", 500, 170, subtitle="Work Queue")
    worker = d.service("functions", 750, 170, subtitle="Queue-Triggered Jobs")
    d.frame("Azure Subscription", [edge, app, database, queue, worker], level="subscription", pad=34)

    d.chain(users, edge, app, flow="ingress", labels=["443"])
    d.connect(app, database, flow="data")
    d.chain(app, queue, worker, flow="async")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("azure_event_driven.png")
    diagram.save_drawio("azure_event_driven.drawio")

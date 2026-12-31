"""Microservices on Cloud Run behind a global load balancer."""
from cloudsketch import Diagram


def build():
    d = Diagram("Microservices on Cloud Run", provider="gcp")

    users = d.block("Users", "HTTPS 443", 0, 160, category="external")
    lb = d.service("load_balancer", 260, 160, subtitle="Global, with Cloud Armor")
    services = d.column([("Cloud Run", "Storefront Service"), ("Cloud Run", "Orders Service"),
                         ("Cloud Run", "Payments Service")], x=540, y=50, category="compute")
    sql = d.service("sql_db", 820, 26, h=110, subtitle="PostgreSQL, Regional", shape="db")
    cache = d.service("cache", 820, 160, subtitle="Session Cache")
    topic = d.service("streaming", 820, 270, subtitle="Order Events")
    worker = d.block("Cloud Run", "Fulfilment Worker", 1080, 270, category="compute")
    bucket = d.service("object_storage", 1340, 270, subtitle="Invoices, Exports")

    ops = d.row([("role:logging", "Request Logs"), ("role:monitoring", "SLOs, Alerts"),
                 ("role:secrets", "Service Credentials"), ("role:registry", "Container Images"),
                 ("Cloud Build", "CI/CD Pipelines")], x=260, y=410, category="platform")
    d.frame("Google Cloud Project - Single Region", [lb, sql, bucket, *ops], level="project", pad=40)

    d.connect(users, lb, label="443", flow="ingress")
    d.fan(lb, services, flow="ingress")
    d.connect(services[0], sql, flow="data")
    d.connect(services[1], cache, flow="data")
    d.connect(services[2], topic, flow="async")
    d.chain(topic, worker, bucket, flow="async")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("cloud_run_services.png")
    diagram.save_drawio("cloud_run_services.drawio")

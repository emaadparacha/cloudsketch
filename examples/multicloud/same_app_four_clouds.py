"""One containerised web application, described once and drawn for four clouds."""
from cloudsketch import Diagram


VARIANTS = ["aws", "azure", "gcp", "ibm"]


def build(provider="aws"):
    """Every block is a role from the service catalogue, so only the provider changes."""
    d = Diagram("Containerised Web Application", provider=provider)

    users = d.block("Users", "HTTPS 443", 0, 160, category="external")
    edge = d.service("cdn_waf", 260, 160, subtitle="Edge Protection")
    lb = d.service("load_balancer", 530, 160, subtitle="Regional Ingress")
    cluster = d.service("kubernetes", 800, 160, subtitle="Three Zones")
    database = d.service("sql_db", 1090, 26, h=110, subtitle="High Availability", shape="db")
    cache = d.service("cache", 1090, 160, subtitle="Session Cache")
    events = d.service("streaming", 1090, 270, subtitle="Domain Events")
    jobs = d.service("functions", 1360, 270, subtitle="Event Handlers")
    files = d.service("object_storage", 1360, 160, subtitle="User Uploads")

    ops = d.row([("role:key_management", "Encryption Keys"), ("role:secrets", "Credentials"),
                 ("role:logging", "Central Logs"), ("role:monitoring", "Metrics, Alerts"),
                 ("role:registry", "Container Images")], x=530, y=410)
    network = d.frame(d.theme["network"], [lb, cluster], level="vpc", pad=30)
    d.frame(d.theme["account"], [edge, network, database, jobs, *ops], level="account", pad=44)

    d.chain(users, edge, lb, cluster, flow="ingress", labels=["443"])
    d.connect(cluster, database, flow="data", via=1040)
    d.connect(cluster, cache, flow="data")
    d.connect(cluster, events, flow="async", via=1040)
    d.connect(events, jobs, flow="async")
    d.connect(jobs, files, flow="data")
    return d


if __name__ == "__main__":
    for provider in VARIANTS:
        diagram = build(provider)
        diagram.save(f"same_app_{provider}.png")
        diagram.save_drawio(f"same_app_{provider}.drawio")

"""Zone-redundant web application on Azure App Service."""
from cloudsketch import Diagram


def build():
    d = Diagram("Web Application on App Service", provider="azure")

    users = d.block("Users", "HTTPS 443", 0, 180, category="external")
    edge = d.service("cdn_waf", 260, 180, subtitle="Global Entry Point")
    entra = d.service("identity", 520, 40, subtitle="User Sign-In")
    app = d.block("App Service", "Web App, Zone Redundant", 520, 180, category="compute")
    bus = d.service("queue", 520, 320, subtitle="Background Work")
    jobs = d.service("functions", 520, 440, subtitle="Queue-Triggered Jobs")
    blob = d.service("object_storage", 820, 40, subtitle="Documents, Media")
    sql = d.block("Azure SQL Database", "Zone Redundant", 820, 156, h=110, category="data", shape="db")
    cache = d.service("cache", 820, 320, subtitle="Sessions, Hot Data")

    ops = d.row([("role:monitoring", "Metrics, Alerts"), ("role:logging", "Application Logs"),
                 ("role:key_management", "Secrets, Certificates"), ("role:backup", "Database Backups")],
                x=1100, y=40, w=200, gap=0)
    for i, block in enumerate(ops):               # restack the row as a column
        block.x, block.y = 1100, 40 + i * 110
    d.frame("Resource Group - Primary Region", [app, bus, jobs, blob, sql, cache, *ops], level="group", pad=36)

    d.chain(users, edge, app, flow="ingress", labels=["443", "443"])
    d.connect(app, entra, label="Sign-In")
    d.connect(app, sql, flow="data")
    d.connect(app, blob, flow="data", via=765)
    d.connect(app, cache, flow="data", via=765)
    d.chain(app, bus, jobs, flow="async")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("web_app.png")
    diagram.save_drawio("web_app.drawio")

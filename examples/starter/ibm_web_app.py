"""A small web application on IBM Cloud: a good first diagram to copy."""
from cloudsketch import Diagram


def build():
    d = Diagram("Web Application", provider="ibm")
    d.default_width = 12

    users = d.block("Users", "HTTPS 443", 0, 40, 170, 62, category="external")
    edge = d.service("cdn_waf", 250, 40, subtitle="WAF, DDoS, DNS")
    app = d.service("containers", 500, 40, subtitle="Web App, Autoscaling")
    database = d.service("sql_db", 750, 16, h=110, subtitle="Private Endpoint", shape="db")
    assets = d.service("object_storage", 500, 170, subtitle="Static Assets")
    keys = d.service("key_management", 750, 170, subtitle="Encryption Keys")
    d.frame("IBM Cloud Account", [edge, app, database, assets, keys], level="account", pad=34)

    d.chain(users, edge, app, flow="ingress", labels=["443"])
    d.connect(app, database, flow="data")
    d.connect(app, assets, flow="data")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("ibm_web_app.png")
    diagram.save_drawio("ibm_web_app.drawio")

"""Three-tier web application on IBM Cloud VPC, spread across three zones."""
from cloudsketch import Diagram, elbow


def build():
    d = Diagram("Three-Tier Web Application on IBM Cloud VPC", provider="ibm",
                legend_labels={"compute": "Compute (Virtual Servers)", "data": "Data"})

    d.container("VPC - Multi-Zone Region", 500, 40, 1010, 440, level="vpc")
    d.container("Web Tier Subnets", 760, 90, 220, 370, level="subnet")
    d.container("App Tier Subnets", 1020, 90, 220, 370, level="subnet")

    users = d.block("Users", "HTTPS 443", 0, 240, 160, 62, category="external")
    cis = d.block("Cloud Internet Services", "WAF, DDoS, DNS", 230, 240, 200, 62)
    alb = d.block("Application Load Balancer", "Public, Multi-Zone", 530, 240, 190, 62)
    db = d.block("Databases for PostgreSQL", "Private Endpoint", 1290, 201, 190, 140,
                 category="data", shape="db")

    web = [d.block("Web Server", f"Zone {z}", 780, 120 * z, 180, 62, category="compute") for z in (1, 2, 3)]
    app = [d.block("App Server", f"Zone {z}", 1040, 120 * z, 180, 62, category="compute") for z in (1, 2, 3)]

    d.row([("Key Protect", "Encryption Keys"), ("Secrets Manager", "Certificates"),
                     ("Cloud Logs", "Platform and App Logs"), ("Cloud Monitoring", "Metrics, Alerts"),
                     ("Object Storage", "Backups, Static Assets")],
          x=500, y=540, category="platform")

    d.arrow(users.right, cis.left, label="443", flow="ingress")
    d.arrow(cis.right, alb.left, label="443", flow="ingress")
    for w, a in zip(web, app):
        d.arrow(elbow(alb.right, w.left, via_x=740), flow="ingress")
        d.arrow(w.right, a.left, flow="ingress")
        d.arrow(elbow(a.right, db.left, via_x=1262), flow="data")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("three_tier_vpc.png")
    diagram.save_drawio("three_tier_vpc.drawio")

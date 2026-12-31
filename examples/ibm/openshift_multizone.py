"""Red Hat OpenShift on IBM Cloud: one cluster with workers in three zones."""
from cloudsketch import Diagram, elbow


def build():
    d = Diagram("Multi-Zone Red Hat OpenShift on IBM Cloud", provider="ibm",
                legend_labels={"compute": "Compute (OpenShift)", "data": "Data and Storage"})

    d.container("VPC - Multi-Zone Region", 520, 0, 860, 460, level="vpc")
    zones = [d.container(f"Zone {i + 1}", 550 + i * 275, 180, 250, 250, level="zone") for i in range(3)]

    users = d.block("Users", "HTTPS 443", 0, 60, 160, 62, category="external")
    cis = d.block("Cloud Internet Services", "Global Load Balancing, WAF", 220, 60, 230, 62)
    alb = d.block("VPC Load Balancer", "OpenShift Router Ingress", 840, 60, 220, 62)
    d.block("OpenShift Control Plane", "IBM-Managed", 1440, 30, 220, 62, category="compute")
    db = d.block("Databases for PostgreSQL", "Private Endpoint", 1440, 176, 220, 130,
                 category="data", shape="db")
    d.block("Container Registry", "Images, Vulnerability Scans", 1440, 360, 220, 62, category="platform")

    workers = []
    for z in zones:
        w = d.block("Worker Nodes", "Application Pods", z.x + 30, 210, 190, 62, category="compute")
        s = d.block("Persistent Volumes", "Block Storage for VPC", z.x + 30, 330, 190, 62, category="data")
        d.arrow(w.bottom, s.top)
        workers.append(w)

    d.row([("Key Protect", "Encryption Keys"), ("Secrets Manager", "Certificates"),
                     ("Cloud Logs", "Cluster and App Logs"), ("Cloud Monitoring", "Metrics, Alerts"),
                     ("Object Storage", "Backups, Registry Data")],
          x=520, y=520, w=190, gap=25, category="platform")

    d.arrow(users.right, cis.left, label="443", flow="ingress")
    d.arrow(cis.right, alb.left, label="443", flow="ingress")
    for w in workers:
        if w.top[0] == alb.bottom[0]:
            d.arrow(alb.bottom, w.top, flow="ingress")
        else:
            d.arrow(alb.bottom, (alb.bottom[0], 140), (w.top[0], 140), w.top, flow="ingress")
    d.arrow(elbow(workers[-1].right, db.left, via_x=1410), label="5432", flow="data")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("openshift_multizone.png")
    diagram.save_drawio("openshift_multizone.drawio")

"""Hub-and-spoke landing zone: Transit Gateway, a management hub and two workload VPCs."""
from cloudsketch import Diagram, elbow


def build():
    d = Diagram("Hub-and-Spoke Landing Zone on IBM Cloud", provider="ibm")

    d.container("On-Premises", 0, 215, 220, 160, level="onprem")
    hub = d.container("Management VPC (Hub)", 480, 20, 300, 200, level="vpc")
    prod = d.container("Workload VPC - Production", 860, 20, 560, 230, level="vpc")
    nonprod = d.container("Workload VPC - Non-Production", 860, 310, 560, 230, level="vpc")

    dc = d.block("Data Centre Network", "Users and Applications", 20, 265, 180, 62, category="external")
    internet = d.block("Internet", "Controlled Egress", 110, 60, 240, 110, category="external", shape="cloud")
    link = d.block("Direct Link", "Private Connectivity", 290, 265, 170, 62)
    tgw = d.block("Transit Gateway", "Routes Hub and Spokes", 540, 265, 180, 62)
    d.block("Bastion or Client VPN", "Administrator Access", 500, 44, 260, 56)
    firewall = d.block("Firewall Appliance Pair", "Inspection, Egress Filtering", 500, 124, 260, 72)

    for box, cluster in ((prod, "Production Cluster"), (nonprod, "Dev and Test Cluster")):
        d.block(cluster, "Kubernetes or OpenShift", box.x + 30, box.y + 40, 230, 62, category="compute")
        d.block("Virtual Servers", "Application Workloads", box.x + 30, box.y + 135, 230, 62, category="compute")
        d.block("Managed Databases", "Private Endpoints", box.x + 330, box.y + 50, 200, 140,
                category="data", shape="db")

    d.row([("Key Protect", "Encryption Keys"), ("Secrets Manager", "Credentials"),
                     ("Cloud Logs", "Central Logging"), ("Activity Tracker", "Audit Events"),
                     ("Security and Compliance", "Posture Scanning")],
          x=380, y=600, w=190, gap=22, category="platform")

    d.arrow(dc.right, link.left, label="Private")
    d.arrow(link.right, tgw.left)
    d.arrow(tgw.top, (tgw.top[0], hub.y + hub.h), both=True)
    d.arrow(elbow(tgw.right, (prod.x, prod.y + 115), via_x=800))
    d.arrow(elbow(tgw.right, (nonprod.x, nonprod.y + 115), via_x=800))
    d.arrow(firewall.left, (internet.x + internet.w, firewall.left[1]), label="Egress")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("hub_spoke_landing_zone.png")
    diagram.save_drawio("hub_spoke_landing_zone.drawio")

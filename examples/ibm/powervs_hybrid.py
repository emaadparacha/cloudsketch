"""Hybrid IBM Power: on-premises AIX and IBM i extended to Power Virtual Server."""
from cloudsketch import Diagram, elbow


def build():
    d = Diagram("Hybrid Cloud for AIX and IBM i with Power Virtual Server", provider="ibm",
                legend_labels={"compute": "Compute (Power and x86)", "data": "Storage"})

    d.container("On-Premises", 0, 120, 230, 230, level="onprem")
    power = d.container("Power Virtual Server Workspace", 800, 20, 480, 250, level="vpc")
    edge = d.container("Edge VPC", 800, 340, 480, 250, level="vpc")

    d.block("AIX and IBM i Systems", "Existing Power Estate", 20, 160, 190, 62, category="external")
    corp = d.block("Corporate Network", "Users and Applications", 20, 257, 190, 62, category="external")
    link = d.block("Direct Link", "Private Connectivity", 300, 257, 170, 62)
    tgw = d.block("Transit Gateway", "Power and VPC Routing", 540, 257, 180, 62)

    aix = d.block("AIX LPARs", "Application and Database", 830, 60, 190, 62, category="compute")
    ibmi = d.block("IBM i LPARs", "Line-of-Business Systems", 830, 170, 190, 62, category="compute")
    storage = d.block("Storage Volumes", "Flash Tiers", 1060, 115, 190, 62, category="data")
    dr = d.block("Power Virtual Server", "Second Region for DR", 1370, 115, 200, 62, category="compute")

    d.block("Bastion or Client VPN", "Administrator Access", 830, 380, 190, 62)
    vpe = d.block("Private Endpoints", "Cloud Service Access", 830, 490, 190, 62)
    d.block("Virtual Servers", "Proxy, Backup, Tooling", 1060, 435, 190, 62, category="compute")
    cos = d.block("Object Storage", "Backups, Archives", 1370, 490, 200, 62, category="platform")
    d.block("Key Protect", "Encryption Keys", 1370, 380, 200, 62, category="platform")

    d.arrow(corp.right, link.left, label="Private")
    d.arrow(link.right, tgw.left)
    d.arrow(elbow(tgw.right, (power.x, power.y + 125), via_x=760))
    d.arrow(elbow(tgw.right, (edge.x, edge.y + 125), via_x=760))
    d.arrow(elbow(aix.right, storage.left, via_x=1040), flow="data")
    d.arrow(elbow(ibmi.right, storage.left, via_x=1040), flow="data")
    d.arrow(storage.right, dr.left, label="Replication", flow="data", both=True)
    d.arrow(vpe.right, cos.left, label="Backups", flow="data")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("powervs_hybrid.png")
    diagram.save_drawio("powervs_hybrid.drawio")

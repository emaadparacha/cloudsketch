"""Multi-account AWS landing zone with a central network account."""
from cloudsketch import Diagram


def build():
    d = Diagram("Multi-Account Landing Zone", provider="aws")

    dc = d.block("Data Centre", "Users and Applications", 0, 390, category="external")
    internet = d.block("Internet", "Inspected Egress", 30, 36, 220, 110, category="external", shape="cloud")
    link = d.service("dedicated_link", 320, 390, subtitle="Private Connectivity")
    tgw = d.service("transit", 580, 390, subtitle="Routes All Accounts")
    firewall = d.service("firewall", 580, 60, subtitle="Inspection VPC")
    d.frame("Network Account", [link, tgw, firewall], level="account", pad=36)

    accounts = []
    for name, y in (("Production Account", 60), ("Development Account", 390)):
        cluster = d.service("kubernetes", 900, y, subtitle="Application Workloads")
        database = d.service("sql_db", 1150, y - 24, h=110, subtitle="Multi-AZ", shape="db")
        vpc = d.frame("Workload VPC", [cluster, database], level="vpc", pad=28)
        accounts.append(d.frame(name, [vpc], level="account", pad=34))
        d.connect(cluster, database, flow="data")

    mgmt = d.row([("AWS Organizations", "Accounts, Guardrails"), ("role:identity", "Workforce Sign-In"),
                  ("Control Tower", "Account Baselines")], x=0, y=690, w=180, gap=18, category="platform")
    sec = d.row([("GuardDuty", "Threat Detection"), ("Security Hub", "Posture Findings"),
                 ("role:audit", "Organisation Trail"), ("role:object_storage", "Log Archive")],
                x=690, y=690, w=170, gap=18, category="security")
    d.frame("Management Account", mgmt, level="account", pad=30)
    d.frame("Security and Log Archive Accounts", sec, level="account", pad=30)

    d.connect(dc, link, label="Private")
    d.connect(link, tgw)
    d.connect(tgw, firewall, both=True)
    d.arrow(firewall.left, (internet.x + internet.w, firewall.left[1]), label="Egress")
    for account in accounts:
        d.connect(tgw, account, via=820)
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("landing_zone.png")
    diagram.save_drawio("landing_zone.drawio")

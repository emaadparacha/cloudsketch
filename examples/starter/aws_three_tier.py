"""A small three-tier application on AWS inside one VPC."""
from cloudsketch import Diagram


def build():
    d = Diagram("Three-Tier Application", provider="aws")
    d.default_width = 12

    users = d.block("Users", "HTTPS 443", 0, 40, 170, 62, category="external")
    balancer = d.service("load_balancer", 250, 40, subtitle="Public Subnets")
    servers = d.service("vm", 500, 40, subtitle="Auto Scaling Group")
    database = d.service("sql_db", 750, 16, h=110, subtitle="Multi-AZ", shape="db")
    cache = d.service("cache", 500, 170, subtitle="Session Cache")
    backups = d.service("backup", 750, 170, subtitle="Daily Snapshots")
    vpc = d.frame("VPC", [balancer, servers, database, cache, backups], level="vpc", pad=28)
    d.frame("AWS Account", [vpc], level="account", pad=36)

    d.chain(users, balancer, servers, flow="ingress", labels=["443"])
    d.connect(servers, database, flow="data")
    d.connect(servers, cache, flow="data")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("aws_three_tier.png")
    diagram.save_drawio("aws_three_tier.drawio")

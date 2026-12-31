"""Serverless API on AWS: CloudFront, API Gateway, Lambda and DynamoDB."""
from cloudsketch import Diagram


def build():
    d = Diagram("Serverless Web API", provider="aws")

    clients = d.block("Web and Mobile Clients", "HTTPS", 0, 160, category="external")
    edge = d.service("cdn_waf", 260, 160, subtitle="Edge Caching, Protection")
    site = d.service("object_storage", 260, 290, subtitle="Static Website")
    cognito = d.block("Amazon Cognito", "User Sign-In", 520, 30, category="security")
    api = d.service("api_gateway", 520, 160, subtitle="REST and WebSocket")
    logic = d.service("functions", 780, 160, subtitle="Business Logic")
    table = d.service("nosql", 1040, 136, h=110, subtitle="Application Data", shape="db")
    queue = d.service("queue", 1040, 290, subtitle="Work Queue")
    worker = d.block("Lambda", "Async Workers", 1300, 290, category="compute")
    mail = d.block("Amazon SES", "Email Notifications", 1560, 290, category="integration")

    ops = d.row([("role:monitoring", "Metrics, Alarms"), ("role:logging", "Function Logs"),
                 ("role:key_management", "Encryption Keys"), ("role:secrets", "API Credentials"),
                 ("role:audit", "API Activity")], x=260, y=440)
    d.frame("AWS Account - Single Region", [edge, site, cognito, mail, *ops], level="account", pad=40)

    d.chain(clients, edge, api, logic, table, flow="ingress", labels=["443"])
    d.connect(edge, site, label="Assets")
    d.connect(api, cognito, label="Authorise")
    d.connect(logic, queue, flow="async", via=1005)
    d.chain(queue, worker, mail, flow="async")
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("serverless_api.png")
    diagram.save_drawio("serverless_api.drawio")

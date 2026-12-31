"""Streaming and batch analytics on Google Cloud with BigQuery."""
from cloudsketch import Diagram


def build():
    d = Diagram("Streaming and Batch Analytics", provider="gcp")

    sources = d.column([("Applications", "Clickstream, Events"), ("Operational Databases", "Change Data Capture"),
                        ("Partner Files", "Daily Drops")], x=0, y=40, category="external")
    topic = d.service("streaming", 270, 40, subtitle="Event Ingest")
    cdc = d.block("Datastream", "Replication", 270, 150, category="integration")
    landing = d.service("object_storage", 270, 260, subtitle="Landing Zone")
    flow = d.service("etl", 540, 150, subtitle="Stream and Batch Pipelines")
    warehouse = d.service("warehouse", 810, 126, h=110, subtitle="Analytics Warehouse", shape="db")
    looker = d.block("Looker", "Dashboards, Exploration", 1080, 95, category="ai")
    vertex = d.service("ml_platform", 1080, 205, subtitle="Training, Prediction")

    dataplex = d.block("Dataplex", "Catalogue, Data Quality", 270, 390, category="security")
    gov = d.row([("role:key_management", "Encryption Keys"),
                 ("role:logging", "Pipeline Logs"), ("role:monitoring", "Freshness Alerts")],
                x=485, y=390)
    d.frame("Google Cloud Project - Analytics", [topic, landing, flow, warehouse, looker, vertex, dataplex, *gov],
            level="project", pad=40)

    for source, target in zip(sources, (topic, cdc, landing)):
        d.connect(source, target, flow="ingress")
    for stage in (topic, cdc, landing):
        d.connect(stage, flow, flow="data", via=495)
    d.connect(flow, warehouse, flow="data")
    d.fan(warehouse, [looker, vertex])
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("data_analytics.png")
    diagram.save_drawio("data_analytics.drawio")

"""Event-driven data pipeline: Event Streams into Code Engine, a lake and a database."""
from cloudsketch import Diagram, elbow


def build():
    d = Diagram("Event-Driven Data Pipeline on IBM Cloud", provider="ibm",
                legend_labels={"compute": "Compute (Serverless)", "data": "Data"})

    d.container("IBM Cloud Region", 240, 0, 1090, 370)

    sources = [d.block(name, sub, 0, y, 180, 62, category="external")
               for name, sub, y in (("Applications", "Business Events", 40),
                                    ("Devices and Sensors", "Telemetry", 150),
                                    ("Operational Databases", "Change Data Capture", 260))]
    streams = d.block("Event Streams", "Managed Apache Kafka", 270, 150, 200, 62, category="platform")
    engine = d.block("Code Engine", "Stream Processing Jobs", 540, 150, 200, 62, category="compute")
    lake = d.block("Object Storage", "Data Lake", 820, 40, 200, 62, category="data")
    query = d.block("watsonx.data", "Lakehouse Queries", 1100, 40, 200, 62, category="data")
    db = d.block("Databases for PostgreSQL", "Serving Store", 820, 126, 200, 110, category="data", shape="db")
    notify = d.block("Event Notifications", "Alert Routing", 820, 270, 200, 62, category="platform")

    bi = d.block("Analytics and BI", "Dashboards, Reports", 1400, 40, 190, 62, category="external")
    apis = d.block("Applications and APIs", "Read Models", 1400, 150, 190, 62, category="external")
    alerts = d.block("Email, SMS, Webhooks", "Operations Teams", 1400, 270, 190, 62, category="external")

    d.row([("Key Protect", "Encryption Keys"), ("Secrets Manager", "Credentials"),
                     ("Cloud Logs", "Pipeline Logs"), ("Cloud Monitoring", "Lag and Throughput")],
          x=240, y=430, w=200, gap=25, category="platform")

    for s in sources:
        if s.right[1] == streams.left[1]:
            d.arrow(s.right, streams.left, flow="ingress")
        else:
            d.arrow(elbow(s.right, streams.left, via_x=215), flow="ingress")
    d.arrow(streams.right, engine.left, label="Topics", flow="ingress")
    d.arrow(elbow(engine.right, lake.left, via_x=780), flow="data")
    d.arrow(engine.right, db.left, flow="data")
    d.arrow(elbow(engine.right, notify.left, via_x=780), flow="data")
    d.arrow(lake.right, query.left, flow="data")
    d.arrow(query.right, bi.left)
    d.arrow(db.right, apis.left)
    d.arrow(notify.right, alerts.left)
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("event_driven_data.png")
    diagram.save_drawio("event_driven_data.drawio")

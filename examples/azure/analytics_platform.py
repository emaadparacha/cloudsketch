"""Modern analytics platform on Azure: ingest, lake, process, serve."""
from cloudsketch import Diagram


def build():
    d = Diagram("Analytics Platform", provider="azure")

    sources = d.column([("Devices and Sensors", "Telemetry"), ("Business Applications", "Transactions"),
                        ("Files and Logs", "Batch Extracts")], x=0, y=40, category="external")
    hubs = d.service("streaming", 270, 40, subtitle="Streaming Ingest")
    factory = d.service("etl", 270, 150, subtitle="Batch Pipelines")
    lake = d.block("Data Lake Storage", "Raw, Curated Zones", 540, 95, category="data")
    spark = d.block("Azure Databricks", "Spark Processing", 810, 95, category="compute")
    warehouse = d.service("warehouse", 1080, 71, h=110, subtitle="Serving Layer", shape="db")
    bi = d.block("Power BI", "Dashboards, Reports", 1350, 40, category="ai")
    ml = d.service("ml_platform", 1350, 150, subtitle="Model Training")

    purview = d.block("Microsoft Purview", "Catalogue, Lineage", 270, 380, category="security")
    gov = d.row([("role:identity", "Access Control"),
                 ("role:key_management", "Encryption Keys"), ("role:monitoring", "Pipeline Health")],
                x=485, y=380)
    d.frame("Azure Subscription - Data Platform", [hubs, factory, lake, spark, warehouse, bi, ml, purview, *gov],
            level="subscription", pad=40)

    d.connect(sources[0], hubs, flow="ingress")
    d.connect(sources[1], hubs, flow="ingress")
    d.connect(sources[2], factory, flow="ingress")
    d.connect(hubs, lake, flow="data")
    d.connect(factory, lake, flow="data")
    d.chain(lake, spark, warehouse, flow="data")
    d.fan(warehouse, [bi, ml])
    return d


if __name__ == "__main__":
    diagram = build()
    diagram.save("analytics_platform.png")
    diagram.save_drawio("analytics_platform.drawio")

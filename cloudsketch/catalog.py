"""A small catalogue mapping generic roles to each cloud's service name.

It lets one description of an architecture be drawn for any provider:

    d = Diagram("My app", provider="gcp")
    d.service("kubernetes", 0, 0)        # a block titled "GKE"

Names change; treat this as a convenience and check it against the provider's
current catalogue. Add or override entries by editing SERVICES.
"""

# role: (category, generic name, {provider: service name})
SERVICES = {
    # network and edge
    "cdn_waf":        ("network", "CDN and WAF", {"aws": "CloudFront + WAF", "azure": "Front Door + WAF",
                                                 "gcp": "Cloud CDN + Cloud Armor", "ibm": "Cloud Internet Services"}),
    "dns":            ("network", "DNS", {"aws": "Route 53", "azure": "Azure DNS", "gcp": "Cloud DNS", "ibm": "DNS Services"}),
    "load_balancer":  ("network", "Load Balancer", {"aws": "Application Load Balancer", "azure": "Application Gateway",
                                                   "gcp": "Cloud Load Balancing", "ibm": "VPC Load Balancer"}),
    "api_gateway":    ("network", "API Gateway", {"aws": "API Gateway", "azure": "API Management",
                                                 "gcp": "Apigee", "ibm": "API Connect"}),
    "private_link":   ("network", "Private Endpoints", {"aws": "PrivateLink", "azure": "Private Link",
                                                       "gcp": "Private Service Connect", "ibm": "Virtual Private Endpoints"}),
    "transit":        ("network", "Transit Hub", {"aws": "Transit Gateway", "azure": "Virtual WAN",
                                                 "gcp": "Network Connectivity Center", "ibm": "Transit Gateway"}),
    "dedicated_link": ("network", "Dedicated Link", {"aws": "Direct Connect", "azure": "ExpressRoute",
                                                    "gcp": "Cloud Interconnect", "ibm": "Direct Link"}),
    "vpn":            ("network", "VPN Gateway", {"aws": "Site-to-Site VPN", "azure": "VPN Gateway",
                                                 "gcp": "Cloud VPN", "ibm": "VPN for VPC"}),
    "nat":            ("network", "NAT Gateway", {"aws": "NAT Gateway", "azure": "NAT Gateway",
                                                 "gcp": "Cloud NAT", "ibm": "Public Gateway"}),
    "firewall":       ("security", "Firewall", {"aws": "Network Firewall", "azure": "Azure Firewall",
                                               "gcp": "Cloud NGFW", "ibm": "Firewall Appliance"}),
    # compute
    "vm":             ("compute", "Virtual Machines", {"aws": "EC2", "azure": "Virtual Machines",
                                                      "gcp": "Compute Engine", "ibm": "Virtual Servers for VPC"}),
    "kubernetes":     ("compute", "Kubernetes Cluster", {"aws": "Amazon EKS", "azure": "AKS",
                                                        "gcp": "GKE", "ibm": "Kubernetes Service"}),
    "containers":     ("compute", "Serverless Containers", {"aws": "ECS on Fargate", "azure": "Container Apps",
                                                           "gcp": "Cloud Run", "ibm": "Code Engine"}),
    "functions":      ("compute", "Functions", {"aws": "Lambda", "azure": "Azure Functions",
                                               "gcp": "Cloud Run functions", "ibm": "Code Engine Functions"}),
    # data and storage
    "sql_db":         ("data", "Relational Database", {"aws": "RDS for PostgreSQL", "azure": "Database for PostgreSQL",
                                                      "gcp": "Cloud SQL", "ibm": "Databases for PostgreSQL"}),
    "nosql":          ("data", "NoSQL Database", {"aws": "DynamoDB", "azure": "Cosmos DB",
                                                 "gcp": "Firestore", "ibm": "Cloudant"}),
    "cache":          ("data", "In-Memory Cache", {"aws": "ElastiCache", "azure": "Azure Managed Redis",
                                                  "gcp": "Memorystore", "ibm": "Databases for Redis"}),
    "object_storage": ("data", "Object Storage", {"aws": "Amazon S3", "azure": "Blob Storage",
                                                 "gcp": "Cloud Storage", "ibm": "Cloud Object Storage"}),
    "block_storage":  ("data", "Block Storage", {"aws": "EBS", "azure": "Managed Disks",
                                                "gcp": "Persistent Disk", "ibm": "Block Storage for VPC"}),
    "warehouse":      ("data", "Data Warehouse", {"aws": "Redshift", "azure": "Synapse Analytics",
                                                 "gcp": "BigQuery", "ibm": "Db2 Warehouse"}),
    "backup":         ("data", "Backup", {"aws": "AWS Backup", "azure": "Azure Backup",
                                         "gcp": "Backup and DR Service", "ibm": "Backup for VPC"}),
    # integration
    "streaming":      ("integration", "Event Streaming", {"aws": "Kinesis Data Streams", "azure": "Event Hubs",
                                                         "gcp": "Pub/Sub", "ibm": "Event Streams"}),
    "queue":          ("integration", "Message Queue", {"aws": "SQS", "azure": "Service Bus",
                                                       "gcp": "Pub/Sub", "ibm": "MQ on Cloud"}),
    "etl":            ("integration", "Data Integration", {"aws": "AWS Glue", "azure": "Data Factory",
                                                          "gcp": "Dataflow", "ibm": "DataStage"}),
    # security and identity
    "identity":       ("security", "Identity Provider", {"aws": "IAM Identity Center", "azure": "Microsoft Entra ID",
                                                        "gcp": "Cloud Identity", "ibm": "IAM"}),
    "key_management": ("security", "Key Management", {"aws": "AWS KMS", "azure": "Key Vault",
                                                     "gcp": "Cloud KMS", "ibm": "Key Protect"}),
    "secrets":        ("security", "Secrets Store", {"aws": "Secrets Manager", "azure": "Key Vault",
                                                    "gcp": "Secret Manager", "ibm": "Secrets Manager"}),
    "bastion":        ("security", "Bastion Access", {"aws": "Session Manager", "azure": "Azure Bastion",
                                                     "gcp": "Identity-Aware Proxy", "ibm": "Client VPN for VPC"}),
    # AI and analytics
    "ml_platform":    ("ai", "ML Platform", {"aws": "SageMaker", "azure": "Azure Machine Learning",
                                            "gcp": "Vertex AI", "ibm": "watsonx.ai"}),
    "llm":            ("ai", "Foundation Models", {"aws": "Amazon Bedrock", "azure": "Microsoft Foundry",
                                                  "gcp": "Vertex AI", "ibm": "watsonx.ai"}),
    "search":         ("ai", "Search Index", {"aws": "OpenSearch Service", "azure": "Azure AI Search",
                                             "gcp": "Vertex AI Search", "ibm": "Databases for Elasticsearch"}),
    # platform services
    "logging":        ("platform", "Logging", {"aws": "CloudWatch Logs", "azure": "Log Analytics",
                                              "gcp": "Cloud Logging", "ibm": "Cloud Logs"}),
    "monitoring":     ("platform", "Monitoring", {"aws": "CloudWatch", "azure": "Azure Monitor",
                                                 "gcp": "Cloud Monitoring", "ibm": "Cloud Monitoring"}),
    "audit":          ("platform", "Audit Trail", {"aws": "CloudTrail", "azure": "Activity Log",
                                                  "gcp": "Cloud Audit Logs", "ibm": "Activity Tracker"}),
    "registry":       ("platform", "Container Registry", {"aws": "Amazon ECR", "azure": "Container Registry",
                                                         "gcp": "Artifact Registry", "ibm": "Container Registry"}),
}


def service_name(role, provider=None):
    """Return (title, category) for a role on a provider; generic name if provider is None."""
    if role not in SERVICES:
        raise KeyError(f"unknown role {role!r}; known roles: {', '.join(sorted(SERVICES))}")
    category, generic, names = SERVICES[role]
    return names.get(provider, generic), category


def roles():
    """All role names, sorted."""
    return sorted(SERVICES)

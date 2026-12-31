"""Colours, categories, container levels and cloud provider themes."""

INK = "#2B2B2B"
MUTED = "#3D4852"
RED = "#D92D20"

# Block categories: name -> (fill colour, legend label)
CATEGORIES = {
    "network":     ("#FFE2BF", "Network and Edge"),
    "compute":     ("#CFE2F8", "Compute"),
    "data":        ("#D5EDD0", "Data and Storage"),
    "integration": ("#FBD9E6", "Integration and Messaging"),
    "security":    ("#FFF1B8", "Security and Identity"),
    "ai":          ("#CDEFEA", "AI and Analytics"),
    "platform":    ("#E8DDF5", "Platform Services"),
    "external":    ("#ECEEF1", None),   # no legend entry
}

# Container levels: name -> fill colour
LEVELS = {
    "account": "#F7F8FA",
    "region":  "#FBFCFE",
    "onprem":  "#FBF6EE",
    "vpc":     "#EDF4FC",
    "zone":    "#F6F9FD",
    "subnet":  "#FFFFFF",
    "group":   "#FDFDFD",
}

# Other names people use for the same levels
LEVEL_ALIASES = {
    "subscription": "account", "project": "account", "tenant": "account",
    "vnet": "vpc", "network": "vpc",
    "resource_group": "group", "namespace": "group", "cluster": "group", "tier": "group",
    "datacenter": "onprem", "datacentre": "onprem",
}

# Arrow styles: name -> line colour
FLOWS = {
    "default": INK,
    "ingress": "#C8553D",
    "data":    "#2E7D32",
    "async":   "#7B4FB5",
}

# Cloud provider themes. The accent colours the provider line under the title
# and the border of account-level containers.
PROVIDERS = {
    None:    {"name": "",                "accent": "#9AA5B1", "account": "Account",              "network": "Network"},
    "aws":   {"name": "AWS",             "accent": "#FF9900", "account": "AWS Account",          "network": "VPC"},
    "azure": {"name": "Microsoft Azure", "accent": "#0078D4", "account": "Azure Subscription",   "network": "Virtual Network"},
    "gcp":   {"name": "Google Cloud",    "accent": "#4285F4", "account": "Google Cloud Project", "network": "VPC Network"},
    "ibm":   {"name": "IBM Cloud",       "accent": "#0F62FE", "account": "IBM Cloud Account",    "network": "VPC"},
}

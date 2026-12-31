"""Regenerate the example notebooks from the package source.

Run from the repository root:  python notebooks/_generate.py
The standalone notebook embeds a copy of the library, so re-run this after
changing anything under cloudsketch/. This writes the notebooks without outputs;
to add the rendered figures back, run from the notebooks folder:

    jupyter nbconvert --to notebook --execute --inplace *.ipynb
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PKG = ROOT / "cloudsketch"
OUT = ROOT / "notebooks"


def code(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [],
            "source": src.strip("\n").splitlines(True)}


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.strip("\n").splitlines(True)}


def notebook(cells):
    return {"cells": cells, "nbformat": 4, "nbformat_minor": 5,
            "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                         "language_info": {"name": "python"}}}


THREE_TIER_BUILD = '''
from cloudsketch import Diagram, elbow

d = Diagram("Three-Tier Web Application on VPC", provider="ibm",
            legend_labels={"compute": "Compute (Virtual Servers)", "data": "Data"})

# Containers go first so they sit behind everything else
d.container("VPC - Multi-Zone Region", 500, 40, 1010, 440, level="vpc")
d.container("Web Tier Subnets", 760, 90, 220, 370, level="subnet")
d.container("App Tier Subnets", 1020, 90, 220, 370, level="subnet")

# Blocks return objects whose edges are arrow anchors
users = d.block("Users", "HTTPS 443", 0, 240, 160, 62, category="external")
cis = d.block("Cloud Internet Services", "WAF, DDoS, DNS", 230, 240, 200, 62)
alb = d.block("Application Load Balancer", "Public, Multi-Zone", 530, 240, 190, 62)
db = d.block("Databases for PostgreSQL", "Private Endpoint", 1290, 201, 190, 140,
             category="data", shape="db")

web = [d.block("Web Server", f"Zone {z}", 780, 120 * z, 180, 62, category="compute") for z in (1, 2, 3)]
app = [d.block("App Server", f"Zone {z}", 1040, 120 * z, 180, 62, category="compute") for z in (1, 2, 3)]

services = [("Key Protect", "Encryption Keys"), ("Secrets Manager", "Certificates"),
            ("Cloud Logs", "Platform and App Logs"), ("Cloud Monitoring", "Metrics, Alerts"),
            ("Object Storage", "Backups, Static Assets")]
d.row(services, x=500, y=540, w=180, category="platform")
'''

THREE_TIER_FLOWS = '''
d.arrow(users.right, cis.left, label="443", flow="ingress")
d.arrow(cis.right, alb.left, label="443", flow="ingress")
for w, a in zip(web, app):
    d.arrow(elbow(alb.right, w.left, via_x=740), flow="ingress")   # right-angle route
    d.arrow(w.right, a.left, flow="ingress")
    d.arrow(elbow(a.right, db.left, via_x=1262), flow="data")
'''

QUICK_START = '''
from cloudsketch import Diagram, elbow

d = Diagram("Quick Start")
d.container("VPC", 0, 0, 480, 220, level="vpc")
app = d.block("App", "3 Workers", 30, 80, 170, 62, category="compute")
db = d.block("Database", "PostgreSQL", 290, 50, 160, 120, category="data", shape="db")
d.connect(app, db, label="5432", flow="data")     # picks the sides and the route for you
d.show(width=9);
'''

HUB_SPOKE = '''
d = Diagram("Hub-and-Spoke Landing Zone", provider="ibm")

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

d.arrow(dc.right, link.left, label="Private")
d.arrow(link.right, tgw.left)
d.arrow(tgw.top, (tgw.top[0], hub.y + hub.h), both=True)
d.arrow(elbow(tgw.right, (prod.x, prod.y + 115), via_x=800))
d.arrow(elbow(tgw.right, (nonprod.x, nonprod.y + 115), via_x=800))
d.arrow(firewall.left, (internet.x + internet.w, firewall.left[1]), label="Egress")
d.show();
'''

MULTICLOUD = '''
def web_app(provider):
    d = Diagram("Containerised Web Application", provider=provider)

    users = d.block("Users", "HTTPS 443", 0, 160, category="external")
    edge = d.service("cdn_waf", 260, 160, subtitle="Edge Protection")
    lb = d.service("load_balancer", 530, 160, subtitle="Regional Ingress")
    cluster = d.service("kubernetes", 800, 160, subtitle="Three Zones")
    database = d.service("sql_db", 1090, 26, h=110, subtitle="High Availability", shape="db")
    cache = d.service("cache", 1090, 160, subtitle="Session Cache")
    events = d.service("streaming", 1090, 270, subtitle="Domain Events")

    network = d.frame(d.theme["network"], [lb, cluster], level="vpc")
    d.frame(d.theme["account"], [edge, network, database, events], level="account", pad=44)

    d.chain(users, edge, lb, cluster, flow="ingress", labels=["443"])
    d.connect(cluster, database, flow="data", via=1040)
    d.connect(cluster, cache, flow="data")
    d.connect(cluster, events, flow="async", via=1040)
    return d
'''


def standalone():
    cells = [
        md("# cloudsketch: standalone notebook (library embedded)\n\n"
           "This notebook carries its own copy of the `cloudsketch` library, so it runs anywhere with nothing "
           "to clone or install beyond matplotlib.\n\n"
           "1. **Part 1** writes the library to an `cloudsketch/` folder next to the notebook.\n"
           "2. **Part 2** uses it to draw a three-tier web application on a VPC.\n\n"
           "If you have the package installed already, use `02_using_installed_library.ipynb` instead."),
        code("# The only dependency (safe to re-run)\n%pip install --quiet matplotlib"),
        md("## Part 1: The library\n\nEach cell writes one file of the package. "
           "These cells are generated from the package source by `notebooks/_generate.py`."),
        code('import os\nos.makedirs("cloudsketch", exist_ok=True)'),
    ]
    for name in ("styles.py", "catalog.py", "diagram.py", "__init__.py"):
        cells.append(code(f"%%writefile cloudsketch/{name}\n" + (PKG / name).read_text()))
    cells += [
        md("## Part 2: Using the library\n\nBuild the diagram: containers, then blocks, then the flows between them."),
        code(THREE_TIER_BUILD),
        code(THREE_TIER_FLOWS),
        md("### Draw it"),
        code("d.show();"),
        md("### Save it\n\nAs an image, and as an editable draw.io file."),
        code('d.save("three_tier_vpc.png")\nd.save_drawio("three_tier_vpc.drawio")'),
    ]
    return notebook(cells)


def installed():
    cells = [
        md("# cloudsketch: using the installed library\n\n"
           "This notebook contains no library code. It installs `cloudsketch` and imports it, which is how "
           "you would normally use it in your own work."),
        md("## Install\n\nRun **one** of the options below. The first installs from this repository and assumes "
           "the notebook is being run from the `notebooks/` folder."),
        code("# Option 1: from a local clone of the repository\n%pip install --quiet ..\n\n"
             "# Option 2: straight from GitHub (replace with the repository's address)\n"
             "# %pip install --quiet git+https://github.com/<owner>/cloudsketch.git"),
        code('import cloudsketch\nprint("cloudsketch", cloudsketch.__version__)'),
        md("## Quick start\n\nA container, two blocks and one arrow."),
        code(QUICK_START),
        md("## A full reference architecture\n\nA hub-and-spoke landing zone: Transit Gateway joins a management "
           "hub to production and non-production VPCs, with Direct Link back to the data centre."),
        code(HUB_SPOKE),
        md("## Save it\n\nAs an image, and as a draw.io file you can keep editing by hand."),
        code('d.save("hub_spoke_landing_zone.png")\nd.save_drawio("hub_spoke_landing_zone.drawio")'),
        md("## One description, four clouds\n\nBlocks can be named by **role** instead of by product. "
           "`d.service(\"kubernetes\", ...)` looks the role up in the built-in catalogue for the diagram's "
           "provider, so the same function draws the architecture for AWS, Azure, Google Cloud or IBM Cloud."),
        code(MULTICLOUD),
        code('for provider in ("aws", "azure", "gcp", "ibm"):\n    web_app(provider).show(width=16)'),
        md("The catalogue is a plain dictionary you can read or extend:"),
        code('from cloudsketch import roles, service_name\n\nprint(len(roles()), "roles")\n'
             'for role in ("kubernetes", "object_storage", "streaming", "key_management"):\n'
             '    print(f"{role:16}", [service_name(role, p)[0] for p in ("aws", "azure", "gcp", "ibm")])'),
        md("## More examples\n\nThe `examples/` folder in the repository has "
           "reference architectures for AWS, Azure, Google Cloud and IBM Cloud, plus provider-neutral software "
           "diagrams, as plain scripts. Each has a `build()` function that returns a `Diagram`."),
    ]
    return notebook(cells)


if __name__ == "__main__":
    for name, nb in (("01_standalone_library_embedded.ipynb", standalone()),
                     ("02_using_installed_library.ipynb", installed())):
        (OUT / name).write_text(json.dumps(nb, indent=1) + "\n")
        print("wrote", name)

# cloudsketch

[![PyPI](https://img.shields.io/pypi/v/cloudsketch)](https://pypi.org/project/cloudsketch/) [![Python](https://img.shields.io/pypi/pyversions/cloudsketch)](https://pypi.org/project/cloudsketch/) [![License: MIT](https://img.shields.io/badge/license-MIT-blue)](https://github.com/emaadparacha/cloudsketch/blob/main/LICENSE)

Draw cloud and software architecture diagrams in a few lines of Python, then save them as an image or as an editable draw.io file. It works for AWS, Azure, Google Cloud, IBM Cloud, or no cloud at all. The only dependency is matplotlib.

**Website:** [emaadparacha.github.io/cloudsketch](https://emaadparacha.github.io/cloudsketch/)

**IBM Cloud** ([code](https://github.com/emaadparacha/cloudsketch/blob/main/examples/starter/ibm_web_app.py))

![A web application on IBM Cloud](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/starter/ibm_web_app.png)

**AWS** ([code](https://github.com/emaadparacha/cloudsketch/blob/main/examples/starter/aws_three_tier.py))

![A three-tier application on AWS](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/starter/aws_three_tier.png)

**Microsoft Azure** ([code](https://github.com/emaadparacha/cloudsketch/blob/main/examples/starter/azure_event_driven.py))

![An event-driven application on Azure](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/starter/azure_event_driven.png)

Each of these is about fifteen lines of Python.

## Why use it

- **Diagrams as code.** A diagram is a short script you can review, diff and regenerate, instead of a binary file someone has to redraw.
- **One description, any cloud.** Name a block by its role (`"kubernetes"`, `"object_storage"`) and the built-in catalogue supplies the right product name for each provider.
- **It hands off cleanly.** `save_drawio()` writes native draw.io shapes with attached arrows, so colleagues who prefer a canvas can keep editing by hand.
- **Not only cloud.** Containers, blocks and arrows are generic, so the same tool draws microservices, delivery pipelines and AI application flows.
- **Nothing to install but matplotlib.** No Graphviz, no icon packs, no browser.

## Install

```
pip install cloudsketch
```

Python 3.9 or later. To work on the library itself, clone the repository and run `pip install -e ".[dev]"`.

## Quick start

```python
from cloudsketch import Diagram

d = Diagram("My architecture", provider="aws")       # aws, azure, gcp, ibm or omit
d.container("VPC", 0, 0, 480, 220, level="vpc")
app = d.block("App", "3 Workers", 30, 80, 170, 62, category="compute")
db = d.service("sql_db", 290, 50, 160, 120, shape="db")   # "RDS for PostgreSQL" on aws
d.connect(app, db, label="5432", flow="data")        # picks sides and route for you

d.show()                          # draw it inline (Jupyter) or in a window
d.save("diagram.png")             # image
d.save_drawio("diagram.drawio")   # editable draw.io / diagrams.net file
```

## Concepts

| Thing | What it is | Options |
|---|---|---|
| **Container** | A labelled region that sits behind blocks | `level`: `account`, `region`, `onprem`, `vpc`, `zone`, `subnet`, `group` (aliases such as `subscription`, `project`, `vnet`, `resource_group`, `namespace`, `cluster` also work) |
| **Block** | A component with a title and optional subtitle | `category`: `network`, `compute`, `data`, `integration`, `security`, `ai`, `platform`, `external`; `shape`: `box`, `db`, `cloud`; `flag`: short red text |
| **Arrow** | A line through two or more points | `flow`: `default`, `ingress`, `data`, `async`; `both=True` for two heads |

Coordinates have y increasing downward, like a whiteboard or a draw.io canvas.

### Layout helpers

| Method | Does |
|---|---|
| `d.row(items, x, y)` / `d.column(items, x, y)` | Lay out several blocks at once. An item is a title, a `(title, subtitle)` pair, or `"role:<name>"` |
| `d.frame(title, boxes, level=...)` | A container sized to wrap the blocks you give it |
| `d.connect(a, b)` | An arrow between two boxes, choosing the sides and a right-angle route |
| `d.chain(a, b, c, ...)` | Connect boxes one after another |
| `d.fan(source, targets)` | Connect one box to several |
| `d.arrow(p1, p2, ...)` and `elbow(start, end, via_x)` | Full manual control when you want it |

Every block and container also has `.left`, `.right`, `.top`, `.bottom` and `.center` anchors.

### Providers and the service catalogue

`Diagram(provider=...)` sets the provider line under the title, the accent on account-level containers, and the names `d.service()` uses.

| Role | AWS | Azure | Google Cloud | IBM Cloud |
|---|---|---|---|---|
| `kubernetes` | Amazon EKS | AKS | GKE | Kubernetes Service |
| `functions` | Lambda | Azure Functions | Cloud Run functions | Code Engine Functions |
| `sql_db` | RDS for PostgreSQL | Database for PostgreSQL | Cloud SQL | Databases for PostgreSQL |
| `object_storage` | Amazon S3 | Blob Storage | Cloud Storage | Cloud Object Storage |
| `streaming` | Kinesis Data Streams | Event Hubs | Pub/Sub | Event Streams |
| `transit` | Transit Gateway | Virtual WAN | Network Connectivity Center | Transit Gateway |
| `key_management` | AWS KMS | Key Vault | Cloud KMS | Key Protect |

There are 35 roles in [`cloudsketch/catalog.py`](https://github.com/emaadparacha/cloudsketch/blob/main/cloudsketch/catalog.py); `cloudsketch.roles()` lists them. Providers rename services often, so treat the catalogue as a convenience and check it against the provider's current names. With no provider, roles use generic names such as "Kubernetes Cluster".

For small diagrams, set `d.default_width = 12` (inches; the default is 22) so the boxes and text render larger.

Colours, legend labels and provider themes live in [`cloudsketch/styles.py`](https://github.com/emaadparacha/cloudsketch/blob/main/cloudsketch/styles.py).

## Examples

Twenty-one diagrams from eighteen scripts, each with a `build()` function you can copy and adapt.

| Folder | Example | What it shows |
|---|---|---|
| `starter` | [`ibm_web_app.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/starter/ibm_web_app.py) | A small web application on IBM Cloud; the best one to copy first |
| `starter` | [`aws_three_tier.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/starter/aws_three_tier.py) | A small three-tier application in one VPC |
| `starter` | [`azure_event_driven.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/starter/azure_event_driven.py) | A small event-driven application on Container Apps |
| `aws` | [`serverless_api.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/aws/serverless_api.py) | CloudFront, API Gateway, Lambda, DynamoDB and an async queue |
| `aws` | [`landing_zone.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/aws/landing_zone.py) | Network, workload, management and security accounts around a Transit Gateway |
| `azure` | [`web_app.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/azure/web_app.py) | Front Door, App Service, Azure SQL, Redis and background jobs |
| `azure` | [`analytics_platform.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/azure/analytics_platform.py) | Event Hubs and Data Factory into a lake, Databricks and Synapse |
| `gcp` | [`cloud_run_services.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/gcp/cloud_run_services.py) | Cloud Run microservices behind a global load balancer |
| `gcp` | [`data_analytics.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/gcp/data_analytics.py) | Pub/Sub, Datastream and Dataflow into BigQuery |
| `ibm` | [`three_tier_vpc.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/ibm/three_tier_vpc.py) | Web, app and database tiers on VPC across three zones |
| `ibm` | [`hub_spoke_landing_zone.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/ibm/hub_spoke_landing_zone.py) | Transit Gateway, a management hub and two workload VPCs |
| `ibm` | [`openshift_multizone.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/ibm/openshift_multizone.py) | Red Hat OpenShift with workers in three zones |
| `ibm` | [`powervs_hybrid.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/ibm/powervs_hybrid.py) | On-premises AIX and IBM i extended to Power Virtual Server |
| `ibm` | [`event_driven_data.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/ibm/event_driven_data.py) | Event Streams into Code Engine, a lake and a serving database |
| `multicloud` | [`same_app_four_clouds.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/multicloud/same_app_four_clouds.py) | One function drawn for AWS, Azure, Google Cloud and IBM Cloud |
| `general` | [`microservices.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/general/microservices.py) | Services, their stores and an event bus, with no cloud named |
| `general` | [`cicd_pipeline.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/general/cicd_pipeline.py) | Commit to production as a flow diagram |
| `general` | [`rag_application.py`](https://github.com/emaadparacha/cloudsketch/blob/main/examples/general/rag_application.py) | A retrieval-augmented generation application |

Run one, or rebuild everything into `docs/images` and `docs/drawio`:

```
python examples/aws/serverless_api.py
python examples/build_all.py
```

### One description, four clouds

The same `build(provider)` function, called four times.

| | |
|---|---|
| ![AWS](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/multicloud/same_app_four_clouds_aws.png) | ![Azure](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/multicloud/same_app_four_clouds_azure.png) |
| ![Google Cloud](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/multicloud/same_app_four_clouds_gcp.png) | ![IBM Cloud](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/multicloud/same_app_four_clouds_ibm.png) |

### Azure: analytics platform
![Azure analytics platform](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/azure/analytics_platform.png)

### Google Cloud: microservices on Cloud Run
![Cloud Run microservices](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/gcp/cloud_run_services.png)

### IBM Cloud: hub-and-spoke landing zone
![Hub-and-spoke landing zone](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/ibm/hub_spoke_landing_zone.png)

### AWS: serverless web API
![Serverless web API](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/aws/serverless_api.png)

### AWS: multi-account landing zone
![Multi-account AWS landing zone](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/aws/landing_zone.png)

### No cloud: microservices, a delivery pipeline and an AI application
![Microservices](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/general/microservices.png)
![CI/CD pipeline](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/general/cicd_pipeline.png)
![RAG application](https://raw.githubusercontent.com/emaadparacha/cloudsketch/main/docs/images/general/rag_application.png)

These diagrams are illustrative starting points, not validated designs. Check service names, availability, sizing and compliance requirements for your own provider, region and workload.

## Notebooks

Two example notebooks are in [`notebooks/`](https://github.com/emaadparacha/cloudsketch/tree/main/notebooks), both saved with their output so the diagrams show on GitHub.

| Notebook | Use it when |
|---|---|
| [`01_standalone_library_embedded.ipynb`](https://github.com/emaadparacha/cloudsketch/blob/main/notebooks/01_standalone_library_embedded.ipynb) | You want one self-contained file. The first cells write the library next to the notebook, the rest use it. |
| [`02_using_installed_library.ipynb`](https://github.com/emaadparacha/cloudsketch/blob/main/notebooks/02_using_installed_library.ipynb) | You have installed the package (or will, in its first cell) and only want to import it. It includes the four-cloud example. |

The embedded copy in the first notebook is generated from the package source by `notebooks/_generate.py`; re-run it after changing the library.

## Development

```
pip install -e ".[dev]"
pytest
```

## Licence

MIT. See [LICENSE](https://github.com/emaadparacha/cloudsketch/blob/main/LICENSE).

cloudsketch is an independent project. It is not affiliated with or endorsed by Amazon Web Services, Microsoft, Google or IBM. Product and service names are trademarks of their respective owners and are used here only to label diagrams.

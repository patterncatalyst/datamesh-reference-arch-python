#!/usr/bin/env python3
"""C4 architecture diagrams for the data mesh site (assets/diagrams/).

Every element and relationship here mirrors the code under examples/lgtm-datamesh/:
service configs, the Helm chart, istio/, keda/, observability/ and openmetadata/.
Change the code, change the spec.

Run from the repo root:
    python3 scripts/diagrams/c4_architecture.py [name ...]
Needs lgtm-diagram-generator with C4 mode; set LGTM_DIAGRAM_GENERATOR to its
scripts/ directory if it isn't at ~/.claude/skills/lgtm-diagram-generator/scripts.
"""
import os
import sys
from pathlib import Path

GEN = os.environ.get("LGTM_DIAGRAM_GENERATOR",
                     str(Path.home() / ".claude/skills/lgtm-diagram-generator/scripts"))
sys.path.insert(0, GEN)
import generate_diagram as g  # noqa: E402

g.OUT = str(Path(__file__).resolve().parents[2] / "assets" / "diagrams")
FIGS = {}


def fig(fn):
    FIGS[fn.__name__[1:].replace("_", "-")] = fn
    return fn


def svc(id_, x, y, w=190, h=105, name=None, tech="FastAPI", desc=None, kind="container", **kw):
    return {"id": id_, "kind": kind, "x": x, "y": y, "w": w, "h": h,
            "name": name or id_, "tech": tech, "desc": desc, **kw}


# ---------------------------------------------------------------------------
@fig
def f17_final_project_data_mesh():
    """Ch02: container diagram of the final project."""
    W, H = 1200, 960
    c4 = [
        {"id": "client", "kind": "person", "x": 150, "y": 70, "w": 230, "h": 120,
         "name": "API client", "desc": "curl, a browser or GraphQL Playground"},
        {"id": "steward", "kind": "person", "x": 890, "y": 70, "w": 230, "h": 120,
         "name": "Data steward", "desc": "Finds data products and their lineage"},
        svc("graphql-gateway", 40, 280, 210, 100, tech="Strawberry GraphQL",
            desc="Composes order and stock reads; owns no data"),
        svc("apicurio", 380, 280, 520, 100, name="Apicurio Registry", tech="Apicurio 3",
            desc="Avro, OpenAPI, Protobuf and GraphQL SDL contracts"),
        svc("inventory-service", 40, 450, 175, 110, tech="FastAPI, gRPC",
            desc="Stock levels; CheckStock"),
        svc("order-service", 320, 450, 180, 110, desc="Places orders; v1 and v2 canary"),
        svc("order-placed", 565, 467, 150, 76, kind="container_queue", tech="Kafka topic, Strimzi"),
        svc("notification-service", 775, 450, 175, 110, tech="Python, aiokafka",
            desc="Records a notification per order"),
        svc("review-service", 985, 450, 155, 110, desc="Product reviews"),
        svc("payment-service", 40, 630, 160, 80, desc="Skeleton", dashed=True),
        svc("shipping-service", 40, 740, 160, 80, desc="Skeleton", dashed=True),
        svc("postgres", 300, 640, 530, 160, name="datamesh-postgres", kind="container_db",
            tech="PostgreSQL, CloudNativePG",
            desc="One cluster, one schema per service: orders, inventory, notifications, "
                 "reviews, payments, shipments"),
        svc("openmetadata", 940, 660, 200, 110, name="OpenMetadata", tech="OpenMetadata 1.x",
            desc="Catalog and lineage"),
    ]
    sql = {"label": "Reads and writes", "tech": "SQL"}
    rels = [
        {"src": "client", "dst": "graphql-gateway", "label": "Queries orders with stock",
         "tech": "GraphQL/HTTP", "lx": -70},
        {"src": "client", "dst": "order-service", "label": "Places orders", "tech": "REST/JSON",
         "via": [[345, 230]], "ddx": -65, "pos": 0.25, "lx": -30},
        {"src": "graphql-gateway", "dst": "inventory-service", "label": "Checks stock",
         "tech": "gRPC", "sdx": -50, "ddx": -40, "lx": 40},
        {"src": "graphql-gateway", "dst": "order-service", "label": "Reads orders",
         "tech": "REST/JSON", "lx": 34, "ly": -4},
        {"src": "order-service", "dst": "inventory-service", "label": "Checks stock",
         "tech": "gRPC", "ly": -20},
        {"src": "order-service", "dst": "apicurio", "label": "Registers schema", "tech": "Avro",
         "sdx": 40, "ddx": -190, "lx": 58},
        {"src": "order-service", "dst": "order-placed", "label": "Publishes", "tech": "Avro",
         "dashed": True, "ly": -26},
        {"src": "order-placed", "dst": "notification-service", "label": "Delivers",
         "dashed": True, "ly": -16},
        {"src": "notification-service", "dst": "apicurio", "label": "Fetches schema by id",
         "tech": "REST", "ddx": 222, "lx": 62},
        {"src": "inventory-service", "dst": "postgres", **sql, "pos": 0.55, "lx": -20, "ly": 18},
        {"src": "order-service", "dst": "postgres", **sql, "sdx": 0, "ddx": -170, "lx": 50},
        {"src": "notification-service", "dst": "postgres", **sql, "ddx": 150, "pos": 0.25,
         "lx": 52},
        {"src": "payment-service", "dst": "postgres", "label": "", "ddy": -25},
        {"src": "shipping-service", "dst": "postgres", "label": "", "ddy": 45},
        {"src": "openmetadata", "dst": "postgres", "label": "Ingests tables", "ly": -14},
        {"src": "openmetadata", "dst": "order-placed", "label": "Ingests topics",
         "via": [[1000, 610], [630, 610]], "ddx": 0, "pos": 0.12, "ly": -12, "sdx": -40},
        {"src": "steward", "dst": "openmetadata", "label": "Browses catalog", "tech": "HTTPS",
         "via": [[1160, 130], [1160, 715]], "pos": 0.15, "lx": -40},
        {"src": "client", "dst": "review-service", "label": "Posts and reads reviews",
         "tech": "REST/JSON", "via": [[905, 230], [1062, 230]], "pos": 0.5, "ly": -14},
    ]
    g.emit("17-final-project-data-mesh", W, H,
           title="Container diagram: the data mesh final project",
           subtitle="seven data products, the event backbone, the registry and the catalog",
           boundaries=[{"x": 20, "y": 245, "w": 1160, "h": 590, "name": "Data mesh",
                        "kind": "system"}],
           c4=c4, rels=rels,
           key={"x": 20, "y": 852, "cols": 3, "colw": 230, "dashed": "asynchronous (events)"})

# ---------------------------------------------------------------------------
KEY_DYN = {"dashed": "asynchronous (events)"}


@fig
def f17_final_project_contracts():
    """Ch04: where each contract lives (container view)."""
    c4 = [
        {"id": "dev", "kind": "person", "x": 40, "y": 80, "w": 220, "h": 120,
         "name": "Developer or CI", "desc": "Runs the publish step after a deploy"},
        svc("publisher", 40, 330, 220, 120, name="Contract publisher",
            tech="publish-discovery-contracts.sh",
            desc="Publishes the three discovery contracts; idempotent"),
        svc("order-service", 460, 80, 240, 105,
            desc="Serves its OpenAPI document at /openapi.json; produces order.placed"),
        {"id": "repo", "kind": "system_ext", "x": 460, "y": 255, "w": 240, "h": 105,
         "name": "Git repository", "desc": "proto/datamesh/inventory/v1/inventory.proto"},
        svc("graphql-gateway", 460, 430, 240, 105, tech="Strawberry GraphQL",
            desc="Serves its schema at /sdl"),
        svc("notification-service", 900, 80, 260, 105, tech="Python, aiokafka",
            desc="Decodes order.placed with the registered schema"),
        svc("apicurio", 900, 300, 260, 170, name="Apicurio Registry", tech="Apicurio 3.3",
            desc="order-placed-value (Avro, runtime); order-service-openapi, "
                 "inventory-grpc-proto, graphql-gateway-sdl (discovery)"),
    ]
    rels = [
        {"src": "dev", "dst": "publisher", "label": "Runs", "tech": "shell", "lx": 24},
        {"src": "publisher", "dst": "order-service", "label": "Fetches /openapi.json",
         "tech": "HTTP", "lx": -14, "ly": -14},
        {"src": "publisher", "dst": "repo", "label": "Reads inventory.proto", "tech": "file",
         "ly": -16},
        {"src": "publisher", "dst": "graphql-gateway", "label": "Fetches /sdl",
         "tech": "HTTP via the KEDA interceptor", "lx": -10, "ly": 22},
        {"src": "publisher", "dst": "apicurio", "via": [[150, 600], [1030, 600]],
         "label": "Publishes OpenAPI, Protobuf and GraphQL SDL", "tech": "Apicurio REST v3",
         "pos": 0.55, "ly": -14},
        {"src": "order-service", "dst": "apicurio", "label": "Registers order.placed schema",
         "tech": "ccompat REST", "lx": 6, "ly": -10},
        {"src": "notification-service", "dst": "apicurio", "label": "Fetches schema by id",
         "tech": "ccompat REST", "lx": 70},
    ]
    g.emit("17-final-project-contracts", 1200, 740,
           title="Container diagram: where each contract lives",
           subtitle="one runtime contract registered by its producer, "
                    "three discovery contracts published by a script",
           c4=c4, rels=rels, key={"x": 20, "y": 640, "cols": 2, "colw": 200})


@fig
def f17_contracts_registry_catalog():
    """Ch04: the catalog (container view)."""
    c4 = [
        {"id": "steward", "kind": "person", "x": 40, "y": 80, "w": 230, "h": 120,
         "name": "Data steward", "desc": "Finds data products, owners and lineage"},
        svc("openmetadata", 40, 340, 230, 130, name="OpenMetadata", tech="OpenMetadata 1.x",
            desc="Tables, topics, owners and lineage; UI and REST API"),
        svc("om-ingest-postgres", 480, 120, 250, 100, tech="Kubernetes Job",
            desc="Catalogs the Postgres schemas as tables"),
        svc("om-ingest-kafka", 480, 290, 250, 100, tech="Kubernetes Job",
            desc="Catalogs the Strimzi topics; no schema registry"),
        svc("om-declare-lineage", 480, 460, 250, 100, tech="Kubernetes Job, Python",
            desc="Declares orders, then order-placed, then notifications"),
        svc("postgres", 920, 105, 240, 130, name="datamesh-postgres", kind="container_db",
            tech="PostgreSQL, CloudNativePG", desc="orders, notifications and the other schemas"),
        svc("kafka", 920, 300, 240, 80, name="datamesh-kafka", kind="container_queue",
            tech="Kafka, Strimzi", desc="order-placed"),
    ]
    rels = [
        {"src": "steward", "dst": "openmetadata", "label": "Browses products and lineage",
         "tech": "HTTPS", "lx": 0},
        {"src": "om-ingest-postgres", "dst": "postgres", "label": "Reads schemas and tables",
         "tech": "SQL", "ly": -16},
        {"src": "om-ingest-kafka", "dst": "kafka", "label": "Lists topics",
         "tech": "Kafka admin API", "ly": -16},
        {"src": "om-ingest-postgres", "dst": "openmetadata", "label": "Writes table entities",
         "tech": "REST", "pos": 0.45, "ly": -18},
        {"src": "om-ingest-kafka", "dst": "openmetadata", "label": "Writes topic entities",
         "tech": "REST", "pos": 0.5, "ly": -18},
        {"src": "om-declare-lineage", "dst": "openmetadata", "label": "Writes lineage edges",
         "tech": "REST", "pos": 0.5, "ly": 18},
    ]
    g.emit("17-contracts-registry-catalog", 1200, 720,
           title="Container diagram: the catalog",
           subtitle="OpenMetadata learns the tables and topics, then records who feeds whom",
           boundaries=[{"x": 455, "y": 80, "w": 300, "h": 500, "kind": "group",
                        "name": "ingest-openmetadata.sh (on demand)"}],
           c4=c4, rels=rels,
           notes=[{"x": 920, "y": 470, "text": "Lineage recorded:", "bold": True, "color": "#333"},
                  {"x": 920, "y": 490, "text": "orders table, then the order-placed", "color": "#333"},
                  {"x": 920, "y": 507, "text": "topic, then the notifications table", "color": "#333"},
                  {"x": 920, "y": 540, "text": "Apicurio is not an ingestion source:", "color": "#555"},
                  {"x": 920, "y": 557, "text": "the Kafka job runs without a registry.", "color": "#555"}],
           key={"x": 20, "y": 610, "cols": 3, "colw": 200})


@fig
def f17_final_project_contract_flow():
    """Ch04: runtime path vs discovery path (dynamic view)."""
    c4 = [
        svc("order-service", 40, 140, 220, 100, desc="Producer"),
        svc("order-placed", 500, 152, 200, 76, kind="container_queue", tech="Kafka topic"),
        svc("notification-service", 940, 140, 220, 100, tech="Python, aiokafka",
            desc="Consumer"),
        svc("apicurio", 450, 330, 300, 100, name="Apicurio Registry", tech="Apicurio 3.3",
            desc="Every contract, versioned"),
        svc("publisher", 40, 560, 220, 105, name="Contract publisher",
            tech="publish-discovery-contracts.sh", desc="Run on demand"),
        svc("om-jobs", 470, 560, 260, 105, name="OpenMetadata ingestion",
            tech="Kubernetes Jobs", desc="Read Postgres and Kafka; declare lineage"),
        svc("openmetadata", 940, 560, 220, 105, name="OpenMetadata", tech="OpenMetadata 1.x",
            desc="Catalog and lineage"),
    ]
    rels = [
        {"src": "order-service", "dst": "apicurio", "step": 1,
         "label": "Registers the schema, gets its id", "tech": "ccompat REST",
         "pos": 0.68, "lx": -95, "ly": 0},
        {"src": "order-service", "dst": "order-placed", "step": 2,
         "label": "Publishes Avro bytes + schema id", "tech": "Kafka", "dashed": True,
         "ly": -26},
        {"src": "order-placed", "dst": "notification-service", "step": 3,
         "label": "Delivers the record", "dashed": True, "ly": -18},
        {"src": "notification-service", "dst": "apicurio", "step": 4,
         "label": "Fetches the writer schema by id", "tech": "ccompat REST",
         "pos": 0.68, "lx": 100, "ly": 0},
        {"src": "publisher", "dst": "apicurio", "step": 5,
         "label": "Publishes OpenAPI, Protobuf, GraphQL SDL", "tech": "Apicurio REST v3",
         "pos": 0.75, "lx": -110, "ly": 0},
        {"src": "om-jobs", "dst": "openmetadata", "step": 6,
         "label": "Writes tables, topics, lineage", "tech": "REST", "ly": -18},
    ]
    g.emit("17-final-project-contract-flow", 1200, 800,
           title="Dynamic diagram: a contract's runtime path and discovery path",
           subtitle="steps 1 to 4 run for every order; steps 5 and 6 run when someone asks",
           boundaries=[
               {"x": 20, "y": 85, "w": 1160, "h": 200, "kind": "group",
                "name": "Runtime path: online, the event fails without it"},
               {"x": 20, "y": 505, "w": 1160, "h": 195, "kind": "group",
                "name": "Discovery path: offline, nothing fails if it is absent"}],
           c4=c4, rels=rels,
           notes=[{"x": 1160, "y": 690, "anchor": "end", "color": "#555",
                   "text": "The catalog does not read Apicurio."}],
           key={"x": 20, "y": 715, "cols": 3, "colw": 230, **KEY_DYN})


@fig
def f11_istio_mesh():
    """Ch06: control plane and data plane on the cluster (deployment view)."""
    def pod(prefix, x, y, label, app, app_tech="FastAPI"):
        b = {"id": prefix, "x": x, "y": y, "w": 340, "h": 135, "kind": "deployment",
             "name": label, "tech": "Pod", "fill": "#ffffff"}
        els = [svc(f"{prefix}-proxy", x + 15, y + 48, 130, 72, name="istio-proxy",
                   tech="Envoy sidecar"),
               svc(f"{prefix}-app", x + 155, y + 48, 170, 72, name=app, tech=app_tech)]
        return b, els
    b1, e1 = pod("v1", 380, 320, "order-service-v1 (version=v1)", "order-service")
    b2, e2 = pod("v2", 380, 475, "order-service-v2 (version=v2)", "order-service")
    b3, e3 = pod("inv", 800, 395, "inventory-service", "inventory-service", "FastAPI, gRPC")
    c4 = [
        {"id": "client", "kind": "person", "x": 60, "y": 75, "w": 230, "h": 115,
         "name": "API client", "desc": "curl or a browser on the host"},
        svc("ingress", 60, 330, 230, 105, name="istio-ingressgateway", tech="Envoy",
            desc="NodePort 30088, published on 127.0.0.1:8088"),
        svc("istiod", 60, 560, 230, 105, tech="Istio control plane",
            desc="Injects sidecars, issues workload certificates"),
        *e1, *e2, *e3,
        svc("graphql-gateway", 400, 672, 220, 55, tech="Strawberry GraphQL"),
        svc("notification-service", 640, 672, 220, 55, tech="Python, aiokafka"),
        svc("postgres", 880, 666, 240, 66, name="datamesh-postgres", kind="container_db",
            tech="PostgreSQL"),
    ]
    rels = [
        {"src": "client", "dst": "ingress", "label": "Sends requests", "tech": "HTTP", "pos": 0.25,
         "lx": 90},
        {"src": "ingress", "dst": "v1-proxy", "label": "Routes by weight", "tech": "HTTP",
         "ly": -16},
        {"src": "ingress", "dst": "v2-proxy", "label": "", "tech": None},
        {"src": "v1", "dst": "inv", "label": "Checks stock", "tech": "gRPC, mTLS",
         "pos": 0.5, "ly": -22},
        {"src": "v2", "dst": "inv", "label": ""},
        {"src": "istiod", "dst": "dm", "label": "Configures sidecars",
         "tech": "xDS", "dashed": True, "ddy": 120, "pos": 0.5, "lx": -150, "ly": 62},
    ]
    g.emit("11-istio-mesh", 1200, 880,
           title="Deployment diagram: the service mesh on the datamesh cluster",
           subtitle="istiod configures a sidecar in every meshed pod; traffic between "
                    "sidecars is mutual TLS",
           boundaries=[
               {"x": 20, "y": 215, "w": 1160, "h": 560, "kind": "deployment",
                "name": "minikube profile datamesh",
                "tech": "Kubernetes 1.36, docker driver, containerd"},
               {"x": 40, "y": 270, "w": 300, "h": 485, "kind": "deployment",
                "name": "istio-system", "tech": "Namespace", "fill": "#f6f8fb"},
               {"id": "dm", "x": 360, "y": 270, "w": 800, "h": 485, "kind": "deployment",
                "name": "datamesh", "tech": "Namespace, istio-injection=enabled",
                "fill": "#f6f8fb"},
               b1, b2, b3,
               {"x": 380, "y": 630, "w": 760, "h": 110, "kind": "group",
                "name": "Opted out: sidecar.istio.io/inject false"}],
           c4=c4, rels=rels,
           key={"x": 20, "y": 790, "cols": 3, "colw": 250,
                "dashed": "control-plane configuration"})


@fig
def f17_service_mesh():
    """Ch06: a canary request through the mesh (dynamic view)."""
    c4 = [
        {"id": "client", "kind": "person", "x": 20, "y": 250, "w": 170, "h": 120,
         "name": "API client", "desc": "curl on the host"},
        svc("ingress", 390, 255, 230, 110, name="istio-ingressgateway",
            tech="Envoy, Istio Gateway", desc="Applies the order-service VirtualService"),
        svc("v1", 680, 120, 230, 105, name="order-service v1", desc="Serves the v1 contract"),
        svc("v2", 680, 400, 230, 105, name="order-service v2",
            desc="Adds currency to the order (v2 contract)"),
        svc("inventory-service", 990, 255, 180, 110, tech="FastAPI, gRPC"),
    ]
    rels = [
        {"src": "client", "dst": "ingress", "step": 1, "label": "Sends a request",
         "tech": "HTTP, 127.0.0.1:8088", "ly": -24, "lx": -20},
        {"src": "ingress", "dst": "v1", "step": 2, "label": "Routes 90% of requests",
         "tech": "subset v1", "lx": -50, "ly": -10},
        {"src": "ingress", "dst": "v2", "step": 3, "label": "Routes 10% of requests",
         "tech": "subset v2", "lx": -50, "ly": 10},
        {"src": "v1", "dst": "inventory-service", "step": 4, "label": "Checks stock",
         "tech": "gRPC, mTLS", "lx": 44, "ly": -10},
        {"src": "v2", "dst": "inventory-service", "step": 4, "label": "Checks stock",
         "tech": "gRPC, mTLS", "lx": 44, "ly": 10},
    ]
    g.emit("17-service-mesh", 1200, 660,
           title="Dynamic diagram: a canary request through the mesh",
           subtitle="re-applying the VirtualService moves the weights: 90/10, then 50/50, "
                    "then 0/100",
           boundaries=[{"x": 360, "y": 90, "w": 820, "h": 440, "name": "Data mesh",
                        "kind": "system"}],
           c4=c4, rels=rels,
           notes=[{"x": 1160, "y": 520, "anchor": "end", "color": "#555",
                   "text": "Rollback is the same edit in reverse; no client changes."}],
           key={"x": 20, "y": 560, "cols": 3, "colw": 230})


@fig
def f17_keda_lag():
    """Ch07: KEDA scales notification-service on consumer lag (dynamic view)."""
    c4 = [
        svc("order-service", 40, 170, 220, 105, desc="Produces order.placed"),
        svc("order-placed", 470, 185, 230, 76, kind="container_queue", tech="Kafka topic"),
        svc("notification-service", 920, 170, 240, 105, tech="Python, aiokafka",
            desc="Deployment, 0 to 3 replicas"),
        svc("keda", 450, 400, 270, 120, name="KEDA operator", tech="KEDA, Kafka scaler",
            desc="ScaledObject: lag threshold 5, polls every 5 s, cooldown 30 s"),
    ]
    rels = [
        {"src": "order-service", "dst": "order-placed", "step": 1, "label": "Publishes events",
         "tech": "Kafka, Avro", "dashed": True, "ly": -26},
        {"src": "keda", "dst": "order-placed", "step": 2,
         "label": "Reads the lag of group notification-service", "tech": "Kafka admin API",
         "lx": 8},
        {"src": "keda", "dst": "notification-service", "step": 3,
         "label": "Scales 0 to 3, one replica per 5 messages", "tech": "Kubernetes API",
         "lx": 70, "ly": 20},
        {"src": "order-placed", "dst": "notification-service", "step": 4,
         "label": "Delivers the backlog", "dashed": True, "ly": -18},
    ]
    g.emit("17-keda-lag", 1200, 680,
           title="Dynamic diagram: KEDA scales notification-service on consumer lag",
           subtitle="an event consumer's demand is the backlog waiting for it",
           boundaries=[{"x": 20, "y": 90, "w": 1160, "h": 470, "name": "Data mesh",
                        "kind": "system"}],
           c4=c4, rels=rels,
           notes=[{"x": 1160, "y": 545, "anchor": "end", "color": "#555",
                   "text": "After 30 s with no lag KEDA scales back to zero."}],
           key={"x": 20, "y": 585, "cols": 3, "colw": 230, **KEY_DYN})


@fig
def f12_keda_http_addon():
    """Ch07: the HTTP add-on wakes the gateway from zero (dynamic view)."""
    c4 = [
        {"id": "client", "kind": "person", "x": 20, "y": 160, "w": 170, "h": 120,
         "name": "API client", "desc": "curl or hey on the host"},
        svc("interceptor", 400, 160, 260, 120, name="HTTP add-on interceptor",
            tech="KEDA HTTP add-on",
            desc="NodePort 30081; routes on Host graphql-gateway.datamesh; holds requests"),
        svc("graphql-gateway", 900, 165, 260, 110, tech="Strawberry GraphQL",
            desc="Deployment, 0 to 3 replicas"),
        svc("scaler", 400, 420, 260, 105, name="HTTP add-on scaler", tech="KEDA HTTP add-on",
            desc="Reports pending requests per host"),
        svc("keda", 900, 420, 260, 105, name="KEDA operator", tech="KEDA",
            desc="HTTPScaledObject: 1 replica per 5 concurrent requests, 0 after 30 s idle"),
    ]
    rels = [
        {"src": "client", "dst": "interceptor", "step": 1, "label": "Sends a GraphQL query",
         "tech": "HTTP, 127.0.0.1:8081", "ly": -24, "lx": -10},
        {"src": "scaler", "dst": "interceptor", "step": 2, "label": "Reads pending requests",
         "tech": "HTTP", "lx": 72},
        {"src": "keda", "dst": "scaler", "step": 3, "label": "Asks for the metric",
         "tech": "gRPC external scaler", "ly": -20},
        {"src": "keda", "dst": "graphql-gateway", "step": 4, "label": "Scales 0 to 1",
         "tech": "Kubernetes API", "lx": 54},
        {"src": "interceptor", "dst": "graphql-gateway", "step": 5,
         "label": "Forwards the held request", "tech": "HTTP", "ly": -22},
    ]
    g.emit("12-keda-http-addon", 1200, 680,
           title="Dynamic diagram: the KEDA HTTP add-on wakes the gateway",
           subtitle="at zero replicas the caller sees added latency, not an error",
           boundaries=[{"x": 370, "y": 90, "w": 810, "h": 470, "name": "Data mesh",
                        "kind": "system"}],
           c4=c4, rels=rels, key={"x": 20, "y": 585, "cols": 3, "colw": 230})


@fig
def f17_keda_http():
    """Ch07: which workload each scaler drives (deployment view)."""
    c4 = [
        svc("keda", 60, 180, 250, 95, name="KEDA operator", tech="KEDA, Kafka scaler"),
        svc("http-addon", 60, 290, 250, 95, name="HTTP add-on", tech="interceptor and scaler"),
        svc("ingress", 60, 485, 250, 95, name="istio-ingressgateway", tech="Envoy"),
        svc("notification-service", 470, 180, 320, 95, tech="Python, aiokafka",
            desc="0 to 3 replicas (ScaledObject)"),
        svc("graphql-gateway", 470, 290, 320, 95, tech="Strawberry GraphQL",
            desc="0 to 3 replicas (HTTPScaledObject)"),
        svc("v1", 830, 415, 310, 95, name="order-service v1",
            desc="Fixed replicas: no autoscaler on the canaried service"),
        svc("v2", 830, 525, 310, 95, name="order-service v2", desc="Fixed replicas"),
    ]
    rels = [
        {"src": "keda", "dst": "notification-service", "label": "Scales on consumer lag",
         "ly": -14},
        {"src": "http-addon", "dst": "graphql-gateway", "label": "Scales on request rate",
         "ly": -14},
        {"src": "ingress", "dst": "v1", "label": "Splits traffic by weight", "tech": "HTTP",
         "pos": 0.35, "ly": -18},
        {"src": "ingress", "dst": "v2", "label": ""},
    ]
    g.emit("17-keda-http", 1200, 760,
           title="Deployment diagram: which workload each scaler drives",
           subtitle="lag for the consumer, requests for the gateway, neither on the "
                    "canaried service",
           boundaries=[
               {"x": 20, "y": 80, "w": 1160, "h": 570, "kind": "deployment",
                "name": "minikube profile datamesh", "tech": "Kubernetes 1.36"},
               {"x": 40, "y": 130, "w": 290, "h": 275, "kind": "deployment", "name": "keda",
                "tech": "Namespace", "fill": "#f6f8fb"},
               {"x": 40, "y": 430, "w": 290, "h": 175, "kind": "deployment",
                "name": "istio-system", "tech": "Namespace", "fill": "#f6f8fb"},
               {"x": 440, "y": 130, "w": 720, "h": 500, "kind": "deployment",
                "name": "datamesh", "tech": "Namespace", "fill": "#f6f8fb"}],
           c4=c4, rels=rels,
           notes=[{"x": 830, "y": 200, "text": "Autoscaling order-service would put", "color": "#555"},
                  {"x": 830, "y": 217, "text": "replica counts and canary weights", "color": "#555"},
                  {"x": 830, "y": 234, "text": "in charge of the same pods.", "color": "#555"}],
           key={"x": 20, "y": 665, "cols": 3, "colw": 230})


@fig
def f17_observability_stack():
    """Ch08: observability across the data products (container view)."""
    c4 = [
        {"id": "operator", "kind": "person", "x": 900, "y": 70, "w": 250, "h": 115,
         "name": "Operator", "desc": "Investigates latency and errors"},
        svc("graphql-gateway", 40, 260, 220, 75, tech="Strawberry GraphQL"),
        svc("order-service", 40, 355, 220, 75),
        svc("inventory-service", 40, 450, 220, 75, tech="FastAPI, gRPC"),
        svc("notification-service", 40, 545, 220, 75, tech="Python, aiokafka"),
        svc("sidecars", 40, 670, 220, 100, name="istio-proxy sidecars", tech="Envoy",
            desc="Request metrics for every meshed pod"),
        svc("tempo", 500, 390, 230, 105, name="Tempo", tech="Grafana Tempo",
            desc="Stores spans; OTLP on 4318"),
        svc("prometheus", 500, 640, 230, 105, name="Prometheus", tech="Prometheus",
            desc="Scrapes pods annotated by Istio"),
        svc("grafana", 900, 390, 250, 105, name="Grafana", tech="Grafana",
            desc="Dashboards over metrics and traces"),
        svc("kiali", 900, 640, 250, 105, name="Kiali", tech="Kiali",
            desc="Live mesh topology and canary split"),
    ]
    otlp = {"dst": "tempo", "label": ""}
    rels = [
        {"src": "graphql-gateway", **otlp},
        {"src": "order-service", **otlp},
        {"src": "inventory-service", **otlp, "label": "Export spans",
         "tech": "OTLP, HTTP/protobuf", "pos": 0.55, "ly": -16},
        {"src": "notification-service", **otlp},
        {"src": "prometheus", "dst": "sidecars", "label": "Scrapes request metrics",
         "tech": "HTTP, Prometheus format", "ly": -16},
        {"src": "grafana", "dst": "tempo", "label": "Queries traces", "tech": "TraceQL",
         "ly": -16},
        {"src": "grafana", "dst": "prometheus", "label": "Queries metrics", "tech": "PromQL",
         "pos": 0.6, "lx": -20},
        {"src": "kiali", "dst": "prometheus", "label": "Reads mesh traffic", "tech": "PromQL",
         "ly": -16},
        {"src": "operator", "dst": "grafana", "label": "Views dashboards",
         "tech": "HTTPS, 127.0.0.1:3000", "sdx": -60, "ddx": -60, "lx": -70},
        {"src": "operator", "dst": "kiali", "label": "Watches the mesh",
         "tech": "HTTPS, 127.0.0.1:20001", "via": [[1170, 128], [1170, 692]], "pos": 0.86,
         "lx": -62},
    ]
    g.emit("17-observability-stack", 1200, 900,
           title="Container diagram: observability across the data products",
           subtitle="services export spans, sidecars expose request metrics, "
                    "the platform collects and correlates",
           boundaries=[
               {"x": 20, "y": 215, "w": 260, "h": 575, "kind": "system", "name": "Data mesh"},
               {"x": 470, "y": 215, "w": 690, "h": 575, "kind": "group",
                "name": "Observability platform"}],
           c4=c4, rels=rels, key={"x": 20, "y": 810, "cols": 3, "colw": 230})


@fig
def f17_reference_data_mesh_architecture():
    """Ch08: the whole reference architecture on minikube (deployment view)."""
    def box(id_, x, y, name, tech, w=178, h=62, kind="container"):
        return {"id": id_, "kind": kind, "x": x, "y": y, "w": w, "h": h, "name": name,
                "tech": tech}
    dm = [("graphql-gateway", "GraphQL"), ("order-service", "FastAPI"),
          ("inventory-service", "FastAPI, gRPC"), ("notification-service", "aiokafka"),
          ("review-service", "FastAPI"), ("payment-service", "FastAPI"),
          ("shipping-service", "FastAPI")]
    c4 = [box(n, 400 + (i % 4) * 190, 300 + (i // 4) * 80, n, t) for i, (n, t) in enumerate(dm)]
    c4 += [
        box("kafka", 400, 470, "datamesh-kafka", "Kafka, Strimzi", kind="container_queue"),
        box("postgres", 590, 462, "datamesh-postgres", "PostgreSQL, CNPG", h=72,
            kind="container_db"),
        box("apicurio", 780, 470, "Apicurio Registry", "Apicurio 3"),
        box("openmetadata", 970, 470, "OpenMetadata", "with OpenSearch"),
        box("strimzi", 400, 570, "Strimzi operator", "Kafka operator"),
        box("istiod", 52, 300, "istiod", "Istio", w=186),
        box("ingress", 52, 380, "istio-ingressgateway", "Envoy", w=186),
        box("kiali", 52, 460, "Kiali", "Kiali", w=186),
        box("keda-op", 52, 600, "KEDA operator", "KEDA", w=186),
        box("http-addon", 52, 680, "HTTP add-on", "KEDA HTTP add-on", w=186),
        box("prometheus", 400, 720, "Prometheus", "Prometheus", w=170),
        box("tempo", 585, 720, "Tempo", "Grafana Tempo", w=170),
        box("grafana", 770, 720, "Grafana", "Grafana", w=170),
        box("cnpg", 975, 720, "CNPG operator", "CloudNativePG", w=175),
        {"id": "tools", "kind": "container_ext", "x": 60, "y": 118, "w": 300, "h": 66,
         "name": "curl, browser, hey, ghz", "tech": "host tools"},
    ]
    rels = [
        {"src": "tools", "dst": "cluster",
         "label": "Reach services on NodePorts published to 127.0.0.1",
         "tech": "HTTP", "sdx": 150, "ddx": 0, "via": [[540, 150]], "pos": 0.5, "lx": 64,
         "ly": -16},
        {"src": "strimzi", "dst": "kafka", "label": "Manages", "lx": 30},
        {"src": "cnpg", "dst": "postgres", "label": "Manages", "via": [[1062, 650],
                                                                     [679, 650]],
         "pos": 0.5, "ly": -12},
        {"src": "istiod", "dst": "dm", "label": "Configures sidecars", "tech": "xDS",
         "dashed": True, "ddy": -150, "pos": 0.5, "ly": -16},
    ]
    g.emit("17-reference-data-mesh-architecture", 1200, 925,
           title="Deployment diagram: the reference architecture on minikube",
           subtitle="one minikube profile; each platform capability in its own namespace",
           boundaries=[
               {"x": 20, "y": 70, "w": 360, "h": 125, "kind": "deployment",
                "name": "Developer workstation", "tech": "Fedora, Docker Engine"},
               {"id": "cluster", "x": 20, "y": 208, "w": 1160, "h": 597, "kind": "deployment",
                "name": "minikube profile datamesh",
                "tech": "Kubernetes 1.36, docker driver, containerd"},
               {"x": 40, "y": 255, "w": 210, "h": 290, "kind": "deployment",
                "name": "istio-system", "tech": "Namespace", "fill": "#f6f8fb"},
               {"x": 40, "y": 555, "w": 210, "h": 230, "kind": "deployment", "name": "keda",
                "tech": "Namespace", "fill": "#f6f8fb"},
               {"id": "dm", "x": 380, "y": 255, "w": 780, "h": 400, "kind": "deployment",
                "name": "datamesh", "tech": "Namespace", "fill": "#f6f8fb"},
               {"x": 380, "y": 675, "w": 575, "h": 110, "kind": "deployment",
                "name": "observability", "tech": "Namespace", "fill": "#f6f8fb"},
               {"x": 965, "y": 675, "w": 195, "h": 110, "kind": "deployment",
                "name": "cnpg-system", "tech": "Namespace", "fill": "#f6f8fb"}],
           c4=c4, rels=rels, key={"x": 20, "y": 820, "cols": 3, "colw": 230,
                                  "dashed": "control-plane configuration"})


@fig
def f18_crc_openshift_topology():
    """Ch11: the chart on OpenShift Local (deployment view)."""
    apps = [("graphql-gateway", "uvicorn :8080"), ("inventory-service", "gRPC :50051"),
            ("notification-service", "Kafka consumer"), ("order-service", "Kafka producer"),
            ("payment-service", "uvicorn :8080"), ("review-service", "uvicorn :8080"),
            ("shipping-service", "uvicorn :8080"), ("apicurio", "registry :8080")]
    c4 = [svc(n, 390 + (i % 4) * 189, 330 + (i // 4) * 80, 182, 64, tech=t)
          for i, (n, t) in enumerate(apps)]
    c4 += [
        {"id": "client", "kind": "person", "x": 60, "y": 75, "w": 240, "h": 110,
         "name": "External client", "desc": "curl or a browser on the host"},
        svc("router", 60, 330, 235, 135, name="router-default", tech="HAProxy",
            desc="Edge TLS Routes: graphql-gateway-datamesh and apicurio-datamesh "
                 "on apps-crc.testing"),
        svc("registry", 60, 620, 230, 110, name="image-registry", tech="OpenShift registry",
            desc="image-registry.openshift-image-registry.svc:5000/datamesh"),
        svc("postgres-0", 420, 590, 240, 85, kind="container_db", tech="StatefulSet, uid 70"),
        svc("kafka-0", 760, 597, 240, 70, kind="container_queue",
            tech="StatefulSet, uid 1000, KRaft"),
    ]
    rels = [
        {"src": "client", "dst": "router", "label": "Calls the Routes", "tech": "HTTPS",
         "pos": 0.25, "lx": 80},
        {"src": "router", "dst": "graphql-gateway", "label": "Forwards", "tech": "HTTP",
         "ly": -14},
        {"src": "router", "dst": "apicurio", "label": "", "via": [[352, 440], [352, 485],
                                                                 [1048, 485]]},
        {"src": "dm", "dst": "registry", "label": "Pull", "tech": None,
         "ddy": 0, "sdy": 200, "pos": 0.5, "ly": -14},
    ]
    g.emit("18-crc-openshift-topology", 1200, 880,
           title="Deployment diagram: the chart on OpenShift Local",
           subtitle="app pods run under restricted-v2, the two stateful pods under nonroot-v2",
           boundaries=[
               {"x": 20, "y": 215, "w": 1160, "h": 560, "kind": "deployment",
                "name": "OpenShift Local", "tech": "CRC 2.64, OpenShift 4.22, single-node VM"},
               {"x": 40, "y": 270, "w": 290, "h": 215, "kind": "deployment",
                "name": "openshift-ingress", "tech": "Namespace", "fill": "#f6f8fb"},
               {"x": 40, "y": 545, "w": 290, "h": 210, "kind": "deployment",
                "name": "openshift-image-registry", "tech": "Namespace", "fill": "#f6f8fb"},
               {"id": "dm", "x": 360, "y": 245, "w": 800, "h": 510, "kind": "deployment",
                "name": "datamesh", "tech": "Project", "fill": "#f6f8fb"},
               {"x": 380, "y": 290, "w": 765, "h": 205, "kind": "group",
                "name": "restricted-v2 SCC, default ServiceAccount, UID from the project range"},
               {"x": 380, "y": 550, "w": 765, "h": 185, "kind": "group",
                "name": "nonroot-v2 SCC, datamesh-infra ServiceAccount, pinned UID"}],
           c4=c4, rels=rels, key={"x": 20, "y": 790, "cols": 3, "colw": 230})


@fig
def f19_crc_image_delivery():
    """Ch11: how images reach OpenShift Local (deployment view)."""
    c4 = [
        {"id": "dockerhub", "kind": "system_ext", "x": 40, "y": 70, "w": 280, "h": 100,
         "name": "docker.io", "desc": "library/postgres:18.6-alpine, apache/kafka:4.3.1"},
        {"id": "quay", "kind": "system_ext", "x": 880, "y": 70, "w": 280, "h": 100,
         "name": "quay.io", "desc": "apicurio/apicurio-registry:3.3.3"},
        svc("podman", 455, 270, 290, 105, tech="podman",
            desc="Builds the 7 service images; pulls and retags postgres and kafka"),
        svc("registry", 455, 530, 290, 115, name="image-registry", tech="OpenShift registry",
            desc="Pushed through default-route-openshift-image-registry.apps-crc.testing"),
        svc("apps", 80, 730, 260, 85, name="7 app pods", tech="Deployments"),
        svc("infra", 470, 730, 260, 85, name="postgres-0, kafka-0", tech="StatefulSets"),
        svc("apicurio", 880, 730, 260, 85, name="apicurio", tech="Deployment"),
    ]
    rels = [
        {"src": "podman", "dst": "dockerhub", "label": "Pulls postgres and kafka",
         "tech": "HTTPS", "pos": 0.6, "lx": -40, "ly": -14},
        {"src": "podman", "dst": "registry", "label": "Pushes app images and mirrored infra",
         "tech": "HTTPS, default route", "pos": 0.3},
        {"src": "apps", "dst": "registry", "label": "Pull", "ly": -12},
        {"src": "infra", "dst": "registry", "label": "Pull mirrored images", "lx": 70},
        {"src": "apicurio", "dst": "quay", "label": "Pulls directly", "tech": "HTTPS",
         "lx": 50},
        {"src": "crc", "dst": "dockerhub", "label": "Direct pull times out",
         "tech": "no Docker Hub egress", "dashed": True, "sdx": -480, "ddx": -40,
         "lx": 75},
    ]
    g.emit("19-crc-image-delivery", 1200, 960,
           title="Deployment diagram: how images reach OpenShift Local",
           subtitle="the host bridges the VM's Docker Hub gap; Apicurio comes from quay.io",
           boundaries=[
               {"x": 400, "y": 215, "w": 400, "h": 180, "kind": "deployment",
                "name": "Developer workstation", "tech": "Fedora"},
               {"id": "crc", "x": 20, "y": 440, "w": 1160, "h": 405, "kind": "deployment",
                "name": "OpenShift Local", "tech": "CRC 2.64, OpenShift 4.22"},
               {"x": 400, "y": 480, "w": 400, "h": 190, "kind": "deployment",
                "name": "openshift-image-registry", "tech": "Namespace", "fill": "#f6f8fb"},
               {"x": 40, "y": 690, "w": 1120, "h": 140, "kind": "deployment",
                "name": "datamesh", "tech": "Project", "fill": "#f6f8fb"}],
           c4=c4, rels=rels, key={"x": 20, "y": 860, "cols": 3, "colw": 230,
                                  "dashed": "blocked path"})


if __name__ == "__main__":
    want = sys.argv[1:] or list(FIGS)
    unknown = [n for n in want if n not in FIGS]
    if unknown:
        sys.exit(f"unknown figure(s) {unknown}; choose from: {', '.join(FIGS)}")
    for name in want:
        FIGS[name]()

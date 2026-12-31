#!/usr/bin/env python3
"""C4 diagrams for the OpenShift Local (CRC) appendix: 18-* and 19-*.

Kept apart from c4_architecture.py because the appendix's host toolchain differs
from the minikube path, and scripts/forbidden-syntax.sh allows that vocabulary only
in appendix files. Shares the helpers and generator setup of c4_architecture.py.

Run from the repo root:
    python3 scripts/diagrams/c4_crc_appendix.py [name ...]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import c4_architecture as base

g, svc = base.g, base.svc
FIGS = {}


def fig(fn):
    FIGS[fn.__name__[1:].replace("_", "-")] = fn
    return fn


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

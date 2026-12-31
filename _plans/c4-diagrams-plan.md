# Plan: bring the architecture diagrams to the C4 model

Status: SCOPED AND BUILT (2026-12-31). Owner decision: convert the 14 architecture
diagrams (section 2A), resolve the duplicates, fix the listed defects, add C4 mode to
lgtm-diagram-generator. Nothing else in the repo (no new L1/L3 views, no CI gate, no
deck rebuild, no em-dash sweep of the conceptual set). Duplicates were resolved by giving
each figure slot a distinct C4 view rather than deleting figures, so no prose changed;
03-minikube-topology was folded into 17-reference-data-mesh-architecture (minikube
deployment view) and deleted. Specs: scripts/diagrams/c4_architecture.py.
Baseline: main @ d9e4af9. Inventory: 36 SVGs in `assets/diagrams/`, 34 referenced
from `_docs/` + `diagrams.html`, 2 orphaned.

## 1. What C4 covers and what it doesn't

C4 (Simon Brown, c4model.com) is a notation for **software architecture**: four zoom
levels (System Context, Container, Component, Code) plus three supplementary views
(System Landscape, Dynamic, Deployment). Its rules:

- Every diagram has a title naming the **diagram type and scope**
  ("Container diagram: data mesh reference platform").
- Every element shows **name, [type: technology], one-line description**.
- Every relationship is a **unidirectional arrow with a verb label and [protocol]**
  ("Publishes order.placed to [Kafka, Avro]").
- Boundaries (software system, deployment node) are explicit and labeled.
- Every diagram carries a **key/legend** explaining shapes, colors, line styles.
- Notation-independent: colors and shapes are free so long as they're consistent
  and keyed. We keep the house palette and map it to C4 element types (light fills,
  dark text; see feedback_diagram_light_boxes).

C4 does not model concepts, timelines, comparisons, or principles. Drawing the
data-architecture history or Dehghani's four principles as Person/Container boxes
would make them harder to read. So the plan splits the set into **convert** and
**keep conceptual**.

## 2. Inventory and classification

### A. Convert to C4 (architecture, runtime, deployment): 14 diagrams become 9-10

| Current file(s) | Chapter | C4 target | Notes |
|---|---|---|---|
| *(new)* | 02 | **L1 System Context** | Data mesh platform as one system; personas: data product owner, data product developer, platform engineer, consumer/analyst; external: container registries (docker.io, quay.io). Source: external-clients row of 17-final-project-data-mesh |
| 17-final-project-data-mesh | 02 | **L2 Container** (application) | 7 services + gateway, Kafka, Postgres (schema per service), Apicurio, OpenMetadata, Prefect, inside a system boundary. Platform tooling (Istio, KEDA, OTel, Prometheus, Tempo, Grafana, Kiali) moves out to the deployment/observability views. Drop the `§17` title leak |
| 17-reference-data-mesh-architecture | 08 | **L2 Container** (observability view) | Near duplicate of the one above. Re-scope to how containers emit OTLP to collector → Prometheus/Tempo → Grafana, Kiali |
| 17-observability-stack | 08 | merge into the observability container view | Same content as the row above at a coarser level; one diagram in ch08, not two |
| 17-final-project-contract-flow | 04 | **Dynamic** | Already has numbered steps 1-8; maps directly to a C4 dynamic diagram. Drop `§17` |
| 17-final-project-contracts + 17-contracts-registry-catalog | 04 | **one L2 Container** (contracts view) | Two diagrams with the same title, both in ch04 (lines 38 and 85). Merge into one |
| 17-keda-lag | 07 | **Dynamic** | 1 KEDA reads consumer-group lag → 2 scales notification-service Deployment 0..N |
| 12-keda-http-addon + 17-keda-http | 07 | **one Dynamic** | Generic version uses `nginx` backends; replace with project-specific graphql-gateway flow. The "why not on order-service" decision moves to prose |
| 11-istio-mesh + 17-service-mesh | 06 | **one Deployment** | Generic version uses Istio-sample names (`reviews-v2`, `details-v1`). Pod nodes for order/inventory with app + istio-proxy containers, istiod in istio-system; canary weights as an annotation |
| 03-minikube-topology *(orphan)* | 02/03 | **Deployment** (minikube) | Revive as the minikube deployment view; ch02 currently has no deployment picture |
| 18-crc-openshift-topology | 11 | **Deployment** (OpenShift Local) | Nodes: CRC VM → project `datamesh` → SCC groups → pods; Routes. Fix text overflow in the 3 left pod boxes, the label overlapping postgres-0, and the dark "External client" box |
| 19-crc-image-delivery | 11 | **Deployment** (supply path) | External registries + host as deployment nodes; fix the label over the docker.io arrow and the black host box |
| *(new, optional)* | 03 | **L3 Component**: order-service | FastAPI router, domain service, repository, Avro producer, Postgres schema. A concrete companion to the conceptual data-product-anatomy |

### B. Keep conceptual (not C4): 20 diagrams, hygiene fixes only

01-architecture-evolution, 01-data-pipeline/warehouse/lake-architecture,
01-data-mesh-decentralized, 17-monolith-to-mesh, 17-operational-vs-analytical,
17-data-mesh-four-principles, 17-platform-planes, 17-principles-to-pieces,
17-value-{domain-ownership,data-product,self-serve,governance},
17-trusted-supply-chain, 17-three-signals, 17-analytical-data-composition,
17-ingestion-streaming-sourcing, 17-data-product-anatomy, 17-api-implementations,
12-hpa-vs-keda.

Hygiene defects found in this group:
- 01-data-mesh-decentralized: footer caption overprints the self-serve platform band.
- 01-architecture-evolution: bottom-row arrows run through "Centralized team (bigger)".
- 17-api-implementations, 17-principles-to-pieces: right column sits flush at x=1180,
  so the right border is clipped.
- 17-*, 01-*: em dashes in titles/captions (house voice is zero em-dash).

### C. Orphans

- 06-k8s-primitives: delete (referenced only in `_plans/archive`).
- 03-minikube-topology: revive (row in A) or delete.

## 3. Cross-cutting findings

1. **Three visual families**: Excalidraw hand-drawn (11-*, 12-*: Nunito, grid
   background), Red Hat flat (18, 19), and the deck generator's style (01-*, 17-*).
   C4 conversion is the moment to unify the converted set on one generator.
2. **11 diagrams have no `.excalidraw` source** (17-api-implementations, keda-http,
   keda-lag, observability-stack, principles-to-pieces, service-mesh, three-signals,
   and the four value-*). They come from `presentation/data-mesh-openshift/makediagrams.js`.
   That breaks the README's "always a pair" rule.
3. **review-service** is deployed (CRC topology shows it) but absent from every
   architecture diagram. It's a skeleton (health probes + schema only). The
   container diagram should show it, marked as skeleton.
4. **Relationships must be verified against code** before drawing: the current
   picture shows GraphQL federation to all five services and gRPC from order to
   payment/shipping. Each C4 arrow needs a code citation (client call, topic,
   proto) in the build notes.
5. **Deck coupling**: `makediagrams.js` / `makediagrams-101.js` and both deck builds
   read these SVGs. Decks get rebuilt last (feedback_decks_last).

## 4. Tooling

`lgtm-diagram-generator` has no C4 primitives (nodes, edges, bands, notes, EIP icons
only). Recommended: add a **C4 mode** to it in `~/Dev/lgtm-skills` (repo first,
then install-all.sh):

- element kinds: `person`, `system`, `system_ext`, `container`, `container_db`
  (cylinder), `container_queue` (pipe), `component`
- each renders name / `[Container: FastAPI]` / description automatically
- `boundary` (system/container) and `deployment_node` (nestable) framing
- `rel` edges with required `label` + `tech`, rendered "verb\n[tech]"
- `dynamic: True` prefixes rel labels with step numbers
- auto-generated key from the kinds used in the spec
- keeps the paired SVG + `.excalidraw` output

Alternatives considered: Structurizr DSL (one model, many views, but adds a
Java/Docker tool and loses the house look); Mermaid C4 (still experimental,
weak layout control); C4-PlantUML (fine notation, off-brand look).

**Automated gate** (per automation-over-advisory): `scripts/check-diagrams.sh`, run in
CI next to the existing guards:
- every SVG referenced from `_docs/`/`diagrams.html` exists and has a `.excalidraw` pair
- no `§`, internal codes, or em dashes in SVG text
- C4 diagrams (files named `c4-*`) contain a title with a C4 type prefix and a key
- no element `<rect>` reaches past the viewBox

## 5. Iterations

| Iter | Scope | Gate |
|---|---|---|
| D1 | C4 mode in lgtm-diagram-generator (lgtm-skills PR) + sample spec | generator tests, sample renders |
| D2 | Verify relationships against code; L1 Context + L2 Container (app) in ch02; `check-diagrams.sh` in CI | Jekyll build, gate green, visual check |
| D3 | Contracts container view + contract-flow dynamic (ch04); observability container view (ch08) | same |
| D4 | KEDA dynamics (ch07); mesh deployment (ch06); minikube deployment (ch02) | same |
| D5 | CRC deployment + image-delivery (ch11) | same |
| D6 | *(optional)* L3 component for order-service (ch03) | same |
| D7 | Hygiene pass on the conceptual set (section 2B) | same |
| D8 | diagrams.html gallery regroup (C4 views vs concepts), delete orphans, rebuild both decks | deck render check |

Each iteration: branch → PR → squash merge; captions rewritten as short human
gloss (feedback_diagram_caption_readability); filenames `c4-<level>-<scope>`
for the new set, old files removed in the same PR as their replacement.

## 6. Open decisions

1. Scope: convert architecture diagrams only (recommended) or force C4 onto every diagram?
2. Tooling: extend lgtm-diagram-generator with a C4 mode (recommended) or adopt Structurizr DSL?
3. Include the optional L3 component diagram (D6)?
4. Revive 03-minikube-topology as a deployment view, or delete it?

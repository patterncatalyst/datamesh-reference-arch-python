// build-deck-c4.js: builds Data_Mesh_on_OpenShift_C4.pptx, a side-by-side
// companion to Data_Mesh_on_OpenShift.pptx. It reuses build-deck.js unchanged
// and swaps the eight architecture slides for the C4 views in assets/diagrams,
// with captions and speaker notes that describe the C4 figure.
//
// Run from presentation/data-mesh-openshift/:  node build-deck-c4.js
// Requires pptxgenjs and sharp (for example NODE_PATH=../data-mesh-101/node_modules).
const fs = require("fs");
const path = require("path");
const sharp = require("sharp");

const SRC = path.join(__dirname, "..", "..", "assets", "diagrams");
const OUT = path.join(__dirname, "dpng-c4");
const OUTFILE = "Data_Mesh_on_OpenShift_C4.pptx";

// Keyed by slide title, because the reference-architecture image appears twice
// and gets a different C4 view each time.
const SWAPS = {
  "The data mesh, at a glance": {
    image: "17-final-project-data-mesh",
    caption: "The data products, the event backbone, the registry and the catalog, and who calls whom. We assemble this piece by piece.",
    notes: "The centerpiece, as a C4 container diagram; we return to the deployed version at the end. Orient only: two people at the top, an API client and a data steward. Inside the boundary, the gateway composes reads over order-service (REST) and inventory-service (gRPC). order-service publishes order-placed, and notification-service consumes it. Every service owns its schema in one Postgres cluster. Apicurio holds the contracts and OpenMetadata catalogs the tables and topics. payment and shipping are dashed because they're skeletons, and review-service is the product added to show the onboarding workflow. Don't explain every box yet; by the end they'll have seen each one built.",
  },
  "Two jobs the registry does": {
    image: "17-final-project-contract-flow",
    caption: "The runtime path fails without the schema; the discovery path runs on demand, and nothing breaks if it's absent.",
    notes: "The conceptual heart of contracts, drawn as a C4 dynamic diagram. Top band, the runtime path: order-service registers the Avro schema once at startup and caches its id (1), publishes Avro bytes plus that id for every order (2), Kafka delivers the record (3), and notification-service fetches the writer schema by id the first time it sees that id, then decodes from its cache (4). The producer can't publish without a registered schema, so the registry is where a compatibility rule, once set, refuses a breaking change; this build sets no rule. Bottom band, the discovery path: a publisher script pushes OpenAPI, Protobuf and GraphQL SDL to the registry (5), and separate ingestion jobs write tables, topics and lineage into OpenMetadata (6). Point at the footnote: the catalog does not read Apicurio today. Don't conflate the two paths.",
  },
  "Discovery and lineage: the catalog": {
    image: "17-contracts-registry-catalog",
    caption: "On-demand jobs read Postgres and Kafka into OpenMetadata and declare the lineage: orders, then order-placed, then notifications.",
    notes: "The catalog, as a C4 container diagram. Three Kubernetes Jobs run on demand from ingest-openmetadata.sh: one catalogs the Postgres schemas as tables, one lists the Strimzi topics, and one declares the lineage edges, orders table to order-placed topic to notifications table. The data steward browses products, owners and lineage in OpenMetadata. Be straight about the gap: Apicurio is not an ingestion source yet, so a topic shows up without its registered schema. The argument still holds: a mesh needs consumers to find and trust products without a central team, so the catalog is a requirement.\n\nDefinitions:\n• OpenMetadata: the data catalog: which products exist, their schemas, owners, and the lineage graph across domains.\n• Lineage: the graph of which products produce and which consume each dataset or event; answers 'if this changes, what's downstream?'\n• Apicurio Registry: the schema and contract registry; stores Avro, Protobuf, OpenAPI and GraphQL SDL and can enforce compatibility.",
  },
  "Elastic products: scale on lag, even to zero": {
    image: "17-keda-lag",
    caption: "An event consumer's demand is the backlog waiting for it: KEDA scales notification-service on consumer lag, from zero to three replicas.",
    notes: "A C4 dynamic diagram of the lag scaler. order-service publishes to order-placed (1). The KEDA operator reads the lag of consumer group notification-service through the Kafka admin API (2) and scales the Deployment from 0 to 3, one replica per 5 messages of lag (3). The consumer then drains the backlog (4). The ScaledObject polls every 5 seconds, and after 30 seconds with no lag KEDA scales back to zero. The teaching point is why not CPU: a consumer idling at 0% CPU with a backlog should scale up, and only lag can see that. Scale to zero makes an elastic data product cost nothing while idle.\n\nDefinitions:\n• KEDA (Kubernetes Event-Driven Autoscaling): scales workloads on external signals (queue lag, request rate), including to zero.\n• Kafka: the distributed event log; domains publish and consume domain events on topics.",
  },
  "Elastic reads: the KEDA HTTP add-on": {
    image: "17-keda-http",
    caption: "Lag drives the consumer and request rate drives the gateway. Neither scaler touches the canaried order-service.",
    notes: "A C4 deployment diagram of which workload each scaler drives. In the keda namespace, the operator scales notification-service on consumer lag, and the HTTP add-on scales graphql-gateway on request rate, both 0 to 3 replicas. The gateway's HTTPScaledObject targets 5 concurrent requests. order-service v1 and v2 have fixed replicas, because the ingress gateway splits their traffic by weight and an autoscaler on a canaried service would fight the split. Host requests enter through the interceptor's NodePort, published on 127.0.0.1:8081, so a scaled-to-zero gateway answers its first request after a short cold start, not with an error.\n\nDefinitions:\n• KEDA (Kubernetes Event-Driven Autoscaling): scales workloads on external signals (queue lag, request rate), including to zero.\n• Canary: a progressive rollout that shifts a fraction of live traffic to a new version, increasing it as confidence grows.",
  },
  "The service mesh: secure by default, shiftable on demand": {
    image: "11-istio-mesh",
    caption: "istiod configures a sidecar in each meshed pod. Sidecar-to-sidecar traffic is mutual TLS, and the ingress gateway splits order-service traffic by weight.",
    notes: "A C4 deployment diagram of the mesh on the datamesh cluster. istiod in istio-system injects sidecars and issues workload certificates, then pushes configuration over xDS. The ingress gateway, published on 127.0.0.1:8088, routes by weight to order-service v1 and v2. Each order-service pod calls inventory-service over gRPC through its sidecar, which carries the mesh's mTLS with no app code. Point at the opted-out group: the gateway sits behind the KEDA HTTP interceptor, and notification-service, Postgres and the platform services also stay out. Security and traffic management become platform properties. The next slide shows the canary weights.\n\nDefinitions:\n• Istio: the service mesh project underlying OpenShift Service Mesh; injects sidecar proxies and controls traffic and security.\n• Sidecar: a proxy container (Envoy) injected next to your app container; carries the mesh's traffic, security and telemetry.\n• istiod: the Istio control plane; issues identities and certificates and pushes routing and policy to every sidecar.\n• mTLS (mutual TLS): both client and server present certificates; the mesh sets it up between sidecars with no app code.\n• Canary: a progressive rollout that shifts a fraction of live traffic to a new version, increasing it as confidence grows.",
  },
  "Observability: the mesh emits, the platform collects": {
    image: "17-observability-stack",
    caption: "Services export spans straight to Tempo, Prometheus scrapes request metrics from the sidecars, and Grafana reads both.",
    notes: "A C4 container diagram of observability. Left: four services, the gateway, order, inventory and notification, run zero-code OpenTelemetry and export spans over OTLP straight to Tempo; there is no collector in this build. The Envoy sidecars expose request metrics, and Prometheus scrapes them. Grafana queries Tempo with TraceQL and Prometheus with PromQL, and Kiali reads the mesh traffic to draw the live topology and canary split. The headline: none of this needs tracing or metrics code in the services.\n\nDefinitions:\n• Prometheus: the metrics database; scrapes request rates, errors and latencies from the mesh sidecars.\n• Tempo: the distributed-tracing backend; stores spans so a request's path across products can be reconstructed.\n• Kiali: the mesh console showing the live service topology and traffic, including the canary split.\n• Grafana: the dashboard layer over metrics and traces.\n• OTLP (OpenTelemetry Protocol): the wire format services use to export spans.",
  },
  "The reference architecture, assembled": {
    image: "17-reference-data-mesh-architecture",
    caption: "One minikube profile, each platform capability in its own namespace: the data products, the mesh, the scalers, the operators and observability.",
    notes: "A callback to the opening container view, now as a C4 deployment diagram. Walk the namespaces once: datamesh holds every data product plus Kafka, Postgres, Apicurio and OpenMetadata; istio-system the mesh; keda the two scalers; observability Prometheus, Tempo and Grafana; cnpg-system the Postgres operator. Host tools reach services on NodePorts published to 127.0.0.1. Name the principle each serves: products for ownership and data as a product, the operators and scalers for self-serve, the mesh and observability for governance.",
  },
};

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const L = require("./deck-lib.js");
  for (const { image } of Object.values(SWAPS)) {
    const buf = await sharp(fs.readFileSync(path.join(SRC, `${image}.svg`)), { density: 200 })
      .flatten({ background: "#ffffff" }).png().toBuffer();
    fs.writeFileSync(path.join(OUT, `${image}.png`), buf);
    const m = await sharp(buf).metadata();
    // deck-lib resolves IMG(name) to dpng/<name>.png; point it at dpng-c4/.
    L.DIMS[`../dpng-c4/${image}`] = { w: m.width, h: m.height };
  }

  const orig = L.diagramSlide;
  const used = new Set();
  L.diagramSlide = (opts) => {
    const swap = SWAPS[opts.title];
    if (!swap) return orig(opts);
    used.add(opts.title);
    return orig({ ...opts, image: `../dpng-c4/${swap.image}`, caption: swap.caption, notes: swap.notes });
  };

  const write = L.pres.writeFile.bind(L.pres);
  L.pres.writeFile = (o) => {
    const missing = Object.keys(SWAPS).filter((t) => !used.has(t));
    if (missing.length) throw new Error(`slide titles not found: ${missing.join("; ")}`);
    return write({ ...o, fileName: OUTFILE });
  };

  require("./build-deck.js");
})().catch((e) => { console.error(e); process.exit(1); });

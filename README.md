# The Wall 🎀

The Wall är en distribuerad webbapplikation där användare kan publicera och läsa meddelanden. Projektet är en del av en containeriseringsuppgift och fokuserar på containerbygge, databaskoppling, driftsättning och återställning i OKD.

## Öppna applikationen

The Wall är driftsatt i OKD och nås via HTTPS.

**URL:** https://wall-web-route-student-tammy-eriksson-lerniastudent-se.apps.okd.cloud2.se/
**Aktuell version:** V2 – Purple Edition 💜

## Teknikstack

| Teknik | Användning |
|---|---|
| Python / Flask | Webbapplikation och API |
| Gunicorn | WSGI-server |
| PostgreSQL | Databas |
| Podman | Containerhantering och imagebygge |
| Quay.io | Container registry |
| OKD | Plattform för driftsättning och orkestrering |

## Containerimage

- **Basimage:** python:3.12-slim
- **Python-version:** 3.12
- **Containerport:** 8080
- **Webbserver:** Gunicorn
- **Workers:** 1
- **Registry:** quay.io
- **Image:** `quay.io/tammye/the-wall:v2`

### Bygga och publicera image

Bygg image:

```powershell
podman build -t quay.io/tammye/the-wall:v2 .
```

Publicera till Quay.io:

```powershell
podman push quay.io/tammye/the-wall:v2
```

## Databas

Applikationen använder PostgreSQL som databas.

- **Image:** `quay.io/kurs/postgresql:2026-10-29`
- **Replicas:** 1
- **Containerport:** 5432
- **Lagring:** PersistentVolumeClaim `wall-db-data`
- **Storlek:** 1Gi
- **StorageClass:** gp3-csi

Databasen använder en Kubernetes Secret (`wall-db-secret`) för autentiseringsuppgifter.
Databasen exponeras internt via en ClusterIP Service på port 5432.

## Webbapplikation

Webbapplikationen driftsätts med ett Deployment-manifest.

- **Image:** quay.io/tammye/the-wall:v2
- **Replicas:** 2
- **Containerport:** 8080
- **ConfigMap:** wall-web-config
- **Secret:** wall-db-secret
- **Readiness, liveness och startup probes:** HTTP-baserade kontroller.

Webbapplikationen exponeras internt via en ClusterIP Service på port 80 och externt via en OKD Route med HTTPS.

### Autoskalning

Projektet använder Horizontal Pod Autoscaler (HPA).

- **Minsta antal repliker:** 2
- **Maximalt antal repliker:** 3
- **CPU-mål:** 50 % utilization

## Projektstruktur

The-Wall/
│
├── app.py
├── Containerfile
├── requirements.txt
├── README.md
├── .gitignore
│
├── docs/
│   ├── evidence/
│   ├── skärmbilder/
│   ├── changes.md
│   ├── verification-log.md
│   └── runbook.md
│
├── manifests/
│   ├── hpa-wall.yaml
│   ├── wall-db-deployment.yaml
│   ├── wall-db-networkpolicy.yaml
│   ├── wall-db-pvc.yaml
│   ├── wall-db-service.yaml
│   ├── wall-web-configmap.yaml
│   ├── wall-web-deployment.yaml
│   ├── wall-web-route.yaml
│   └── wall-web-service.yaml
│
└── tester/
    ├── load_generator.py
    ├── network-test-client.yaml
    ├── wall-load-generator-configmap.yaml
    └── wall-load-generator.yaml

## Dokumentation

- docs/changes.md – ändringslogg.
- docs/verification-log.md` – verifieringar och testresultat.
- docs/evidence/ – tekniska testbevis.
- docs/skärmbilder/ – skärmbilder från applikationen.
- docs/runbook.md – driftinstruktioner för installation, felsökning, lösenordsbyte, rollback och återställning.

## Källkod

GitHub-repository: https://github.com/TammyEri/the-wall
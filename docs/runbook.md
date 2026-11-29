# The Wall – Runbook
## Driftöverlämning och återställning

**Applikation:** The Wall  
**Plattform:** OKD  
**Databas:** PostgreSQL  
**Container registry:** quay.io/tammye  
**Aktuell applikationsversion:** V2

## 1. Imagebygge och publicering

Applikationen byggs med Podman utifrån projektets Containerfile.

### Förutsättningar
- Podman installerat.
- Tillgång till projektets Git-repository.
- Inloggning till Quay.io.

### Bygga containerimage

Stå i projektets rotkatalog och kör:
podman build -t quay.io/tammye/the-wall:v2 .

### Publicera image
podman push quay.io/tammye/the-wall:v2

Kontrollera att imagen finns i Quay.io innan den används i OKD.

## 2. Installation och driftsättning

Applikationen driftsätts i OKD med YAML-manifesten i katalogen manifests/.

### Förutsättningar

Följande resurser krävs:
- Kubernetes Secret: wall-db-secret
- PersistentVolumeClaim: wall-db-data
- ConfigMap: wall-web-config

Databasens autentiseringsuppgifter ska finnas i Secret och får inte lagras direkt i Git.

### Driftsättningsordning

**Steg 1 – Skapa lagring**
oc apply -f manifests/wall-db-pvc.yaml

Kontrollera:
oc get pvc

PVC ska ha status Bound.

**Steg 2 – Driftsätt databasen**
oc apply -f manifests/wall-db-service.yaml
oc apply -f manifests/wall-db-deployment.yaml

Vänta på att databasen startar:
oc rollout status deployment/wall-db

**Steg 3 – Driftsätt webbapplikationen**
oc apply -f manifests/wall-web-configmap.yaml
oc apply -f manifests/wall-web-service.yaml
oc apply -f manifests/wall-web-deployment.yaml

**Steg 4 – Driftsätt övriga resurser**
oc apply -f manifests/wall-db-networkpolicy.yaml
oc apply -f manifests/wall-web-networkpolicy.yaml
oc apply -f manifests/wall-web-route.yaml
oc apply -f manifests/hpa-wall.yaml

Kontrollera att filnamnen motsvarar de manifest som finns i projektets katalog.
## 3. Verifiering

Efter installation ska följande kontroller genomföras.

### Kontrollera Pods
oc get pods

Förväntat resultat:
- Databasen: 1/1 Running.
- Webbapplikationen: 2/2 Pods med 1/1 Running.

### Kontrollera Deployments
oc get deployments


Databasens Deployment ska vara 1/1 och webbens Deployment 2/2.

### Kontrollera Services och endpoints
oc get services
oc get endpoints wall-db

Databasens Service ska exponera port 5432 och ha tillgängliga endpoints när databaspodden är redo.

### Kontrollera HPA
oc get hpa

Förväntad konfiguration:
- Minsta antal repliker: 2.
- Maximalt antal repliker: 3.
- CPU-mål: 50 %.

### Kontrollera Route
oc get route

Applikationen ska vara tillgänglig via HTTPS.

### Kontrollera health endpoint
Invoke-WebRequest https://wall-web-route-student-tammy-eriksson-lerniastudent-se.apps.okd.cloud2.se/health -UseBasicParsing

Förväntat resultat: HTTP 200 OK.

## 4. Lösenordsbyte

Databasens autentiseringsuppgifter hanteras genom Kubernetes Secret wall-db-secret.
Vid lösenordsbyte måste både PostgreSQL-användarens lösenord och motsvarande värde i Secret uppdateras.

### Arbetsgång

1. Säkerställ att rätt databas och användare identifierats.
2. Ändra lösenordet för den aktuella PostgreSQL-användaren med `ALTER ROLE` i PostgreSQL.
3. Uppdatera `POSTGRES_PASSWORD` i Secret `wall-db-secret`.
4. Kontrollera att webbapplikationens konfiguration använder det nya lösenordet.
5. Starta om webbapplikationens Pods så att de läser in de uppdaterade uppgifterna.
6. Verifiera databasanslutningen och applikationens funktion.

**Viktigt:** Att uppdatera Secret ändrar inte automatiskt lösenordet för en redan existerande PostgreSQL-användare. Databasens användarlösenord måste därför ändras separat.

Lösenord får aldrig skrivas in direkt i Git-repository eller sparas i dokumentation.

## 5. Felsökning

### Kontrollera Pod-status
oc get pods


### Kontrollera loggar

Databas:
oc logs deployment/wall-db


Webbapplikation:
oc logs deployment/wall-web


### Beskriv en Pod
oc describe pod <podnamn>

### Kontrollera databasens endpoints
oc get endpoints wall-db

Om databastjänsten saknar endpoints ska Service-selector, Pod-labels och databaspoddens status kontrolleras.

### Vanliga problem

| Problem | Kontroll / åtgärd |
|---|---|
| Pod är inte Ready | Kontrollera probes och Pod-loggar |
| Databasen är inte tillgänglig | Kontrollera PostgreSQL-loggar och Service-endpoints |
| HTTP 503 | Kontrollera databasanslutning och applikationsloggar |
| Image kan inte hämtas | Kontrollera image-namn, tagg och registry |
| HPA visar Unknown | Kontrollera att Pods körs och att CPU-mätvärden finns |
| PVC är inte Bound | Kontrollera PVC och tillgänglig StorageClass |

## 6. Rollback

Vid problem efter en ny applikationsversion kan webbens Deployment återställas till en tidigare revision.

Kontrollera tillgängliga revisioner:
oc rollout history deployment/wall-web

Återställ föregående revision:
oc rollout undo deployment/wall-web

Verifiera återställningen:
oc rollout status deployment/wall-web
oc get pods

Kontrollera därefter applikationen via Route.

**Viktigt:** Rollback av webbapplikationen ska inte innebära att databasen eller dess PVC återställs eller raderas. Databasinformationen ska bevaras.

## 7. Kontrollerad omstart med bevarad databasvolym

Vid planerad omstart ska skrivningar stoppas innan databasen stängs ned.

### Steg 1 – Förbered återställningen

Ta bort HPA tillfälligt för att förhindra automatisk skalning under nedstängningen:
oc delete hpa wall-web-hpa


### Steg 2 – Stoppa webbapplikationen
oc scale deployment/wall-web --replicas=0


Kontrollera att webbens Pods har avslutats:
oc get pods


### Steg 3 – Stoppa databasen
oc scale deployment/wall-db --replicas=0


Verifiera att databaspodden har avslutats.

### Steg 4 – Återskapa resurser

Vid fullständig återskapning kan Deployments och Services tas bort och skapas på nytt från befintliga manifest.

Följande resurser ska bevaras:
- Secret wall-db-secret
- PVC wall-db-data
- Databasvolymen som är kopplad till PVC:n

**Ta aldrig bort PVC:n vid en vanlig återställning.**

Återskapa databasens Service och Deployment:
oc apply -f manifests/wall-db-service.yaml
oc apply -f manifests/wall-db-deployment.yaml


Vänta på att databasen blir redo:
oc rollout status deployment/wall-db

Återskapa webbens resurser:
oc apply -f manifests/wall-web-service.yaml
oc apply -f manifests/wall-web-deployment.yaml

Återskapa HPA:
oc apply -f manifests/hpa-wall.yaml

### Steg 5 – Verifiera återställningen
oc get pods
oc get deployments
oc get pvc
oc get hpa
oc get route

Verifiera slutligen att:
- Databasen är Running.
- Webbens två Pods är Ready.
- PVC fortfarande är Bound.
- HPA fungerar.
- Route är tillgänglig.
- Tidigare meddelanden finns kvar.
- Nya meddelanden kan sparas.

## 8. Viktiga resurser

| Resurs | Namn | Funktion |
|---|---|---|
| Deployment | wall-db | PostgreSQL |
| Deployment | wall-web | Webbapplikation |
| Service | wall-db | Intern databasanslutning |
| Service | wall-web | Intern webbanslutning |
| PVC | wall-db-data | Persistent databaslagring |
| Secret | wall-db-secret | Databasuppgifter |
| ConfigMap | wall-web-config | Webbkonfiguration |
| HPA | wall-web-hpa | Autoskalning |
| Route | wall-web-route | Extern HTTPS-åtkomst |

**Applikationens Route:**

https://wall-web-route-student-tammy-eriksson-lerniastudent-se.apps.okd.cloud2.se/

*Runbook för driftöverlämning av The Wall. Dokumentet beskriver installation, verifiering, felsökning, rollback och återställning med bevarad databasvolym.*
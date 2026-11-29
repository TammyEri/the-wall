# Verifieringsprotokoll

## V1 – Bygge och start
- Krav-ID: V1
- Datum/tid: ca 11-12 nov, 19 nov 18.40, 22 nov 14.00
- Kommando: 
podman build -t the-wall:v1 .
podman run --name database ...
podman run --name wall-web ...
podman push quay.io/tammye/the-wall:v1.
- Förväntat resultat: Containerfile ska kunna byggas och applikationen ska starta med Gunicorn och ansluta till en tom PostgreSQL-databas.
- Faktiskt resultat: Egen image byggd och startad. PostgreSQL initierades vid Gunicorn-start. Webbappen kunde ansluta till databasen och visa samt spara meddelanden.
Imagen laddades upp till Quay.io utan fel. Repositoryt verifierades som Public och taggen v1 var synlig.
- Bevis: 
Källkod:
-Git commit: e54ee9e
-Commit message: Initial project setup
-Datum: 2026-11-12
Containerfile och app.py
docs/evidence/V1-persistens-databas.txt Terminalutskrift av lyckad PostgreSQL-initiering
docs/evidence/V1-terminalutskrift.txt – image-ID och image-information
docs/skärmbilder/V1-the-wall-running.png Skärmbild av fungerande The Wall med sparat meddelande
docs/skärmbilder/V1-quay-push.png – lyckad publicering till Quay.io
docs/skärmbilder/V1-quay-tag.png – repository och publicerad tagg v1

## V2 – Trafikkedja
- Krav-ID: V2
- Datum/tid: 22 nov ca 20.30, 23 nov ca 14.00
- Kommando:
oc get pods
oc get endpoints
- Förväntat resultat: Båda pods ska vara running och ready.
Services ska peka mot rätt Pods och portar.
- Faktiskt resultat:
wall-db och wall-web var Running, Ready 1/1
wall-db endpoint: 10.131.0.93:5432
wall-web endpoint: 10.131.0.124:8080
HTTPS fungerar. Kunde öppna The Wall, skriva ett meddelande och läsa det igen efter siduppdatering.
- Bevis:
Route-adress: https://wall-web-route-student-tammy-eriksson-lerniastudent-se.apps.okd.cloud2.se/
docs/skärmbilder/V2-okd-pods.png
docs/skärmbilder/V2-okd-endpoints.png

## V3 – Nätverk
- Krav-ID: V3
- Datum/tid: 23 nov, 24 nov, 27 nov
- Kommando:
oc apply -f manifests/wall-db-networkpolicy.yaml
oc get networkpolicy
oc describe networkpolicy wall-db-networkpolicy
oc exec network-test-client -- python -c "import urllib.request; print(urllib.request.urlopen('http://wall-web', timeout=5).status)"
Klienttest mot http://wall-web med Python urllib.
Klienttest mot wall-db:5432 med Python socket.
Förväntat resultat:  Webbapplikationen ska kunna kommunicera med databasen. En separat klient-Pod ska kunna nå webbappen men blockeras från direkt åtkomst till databasen på TCP-port 5432.
Faktiskt resultat:
NetworkPolicy skapades. Webbapplikationen kunde fortfarande spara och läsa meddelanden. Den separata klient-Podden fick HTTP 200 vid anrop till webbens Service.
- Bevis: 
Skärmbilder på NetworkPolicy
HTTP 200 från klient-Podden
Resultatet från testet mot databasens TCP-port 5432.

## V4 – Säkerhet
- Krav-ID: V4
- Datum/tid: 25 nov, 26 nov, 27 nov
- Kommando:
oc exec deployment/wall-web -- id, oc exec deployment/wall-db -- id
oc describe pod <pod-namn> samt oc get pod <pod-namn> -o jsonpath='{.spec.containers[0].securityContext}'.
- Förväntat resultat: Både webbapplikationen och databasen körs som icke-root med begränsade säkerhetsinställningar.
- Faktiskt resultat: Båda komponenterna körs med UID 1000940000 och använder OKD:s SCC restricted-v2 samt seccomp-profilen RuntimeDefault. Säkerhetskontexten visar runAsNonRoot: true, allowPrivilegeEscalation: false och capabilities.drop: ["ALL"].
- Bevis: docs/skärmbilder/V4-web-db-security.png

## V5 – Lösenordsbyte
- Krav-ID: V5
- Datum/tid: 27 nov, 28 nov
- Kommando:
\password walluser – ändrade PostgreSQL-användarens lösenord.
Uppdaterade Kubernetes Secret wall-db-secret med det nya lösenordet.
oc rollout restart deployment/wall-web – startade om webbapplikationen.
Testade autentisering via en tillfällig klient-Pod med psql -h wall-db -U walluser -d walldb -W.
- Förväntat resultat:  Det gamla lösenordet nekas och det nya accepteras. Webbappen kan åter ansluta till databasen, läsa befintliga meddelanden och skriva nya.
- Faktiskt resultat: Det gamla lösenordet nekades med password authentication failed. Det nya lösenordet accepterades och PostgreSQL returnerade walluser. Webbappen genomförde en lyckad utrullning och kunde läsa samt skriva meddelanden. Samtliga tidigare meddelanden fanns kvar.
- Bevis:
V5-old-password-rejected.png 
V5-new-password-accepted.png, 
V5-web-after-password-rotation.png

## V6 – Persistens
- Krav-ID: V6
- Datum/tid: 26 nov, 28 nov
- Kommando:
oc get pvc wall-db-data
oc describe pvc wall-db-data
oc get pod -l app.kubernetes.io/name=wall-db -o custom-columns="NAME:.metadata.name,UID:.metadata.uid"
oc get pvc wall-db-data -o custom-columns="NAME:.metadata.name,UID:.metadata.uid"
oc delete pod wall-db-dbb579f7b7-vhf62
oc get pods -l app.kubernetes.io/name=wall-db -w
oc exec deployment/wall-db -- psql -U walluser -d walldb -c "SELECT COUNT(*) FROM messages;"
Port-forward till två separata webb-Pods och HTTP-anrop via respektive lokal port.
- Förväntat resultat: Databasens PVC ska behålla samma UID efter att databaspodden ersatts. En ny databas-Pod ska skapas automatiskt och befintliga meddelanden ska finnas kvar. Två olika webb-Pods ska kunna läsa samma lagrade meddelanden.
- Faktiskt resultat: PVC:n wall-db-data hade status Bound, kapacitet 1 GiB och access mode RWO. Efter att databaspodden raderats skapades en ny Pod automatiskt. Pod-UID ändrades från d7aae2df-dd34-4065-9a27-3f4bf5d83fae till 278c7805-8964-4f81-842f-8c9bfb4b230b, medan PVC-UID förblev 3aec1151-495a-4517-84d8-993a2e8bcfe7. SQL-kontrollen visade att samtliga sex meddelanden fanns kvar. Två separata webb-Pods testades via port-forwarding. Båda returnerade samma sex meddelanden med identiska författare, texter och tidsstämplar. Detta verifierade att webbinstanserna använder samma centrala databas.
- Bevis:
V6-pvc-status.png
V6-database-messages.png
V6-before-pod-deletion.png
V6-after-pod-deletion.png
V6-web-pod-1.png
V6-web-pod-2.png

## V7 – Skalning
- Krav-ID: V7
- Datum/tid: 25 nov ca 14, 26 nov ca 15, 27 nov
- Kommando:
oc describe hpa wall-web-hpa
oc adm top pods
oc get pods -l app.kubernetes.io/name=wall-web
Lastgeneratorn kördes via en separat Pod med HTTP GET-anrop mot wall-web.
- Förväntat resultat: HPA ska skala webbapplikationen från 2 till 3 repliker när CPU-belastningen överstiger målet 50 % och därefter skala tillbaka till 2 repliker när belastningen upphör.
- Faktiskt resultat: Det första belastningstestet gav 448 lyckade HTTP 200-anrop men aktiverade inte autoskalningen eftersom CPU-användningen var för låg. Lastgeneratorn justerades till fyra samtidiga arbetstrådar och utan paus mellan anropsomgångarna. Vid det andra testet ökade CPU-användningen till 185 % och HPA skalade webbapplikationen från 2 till 3 repliker. Efter att belastningen upphörde sjönk CPU-användningen och HPA skalade tillbaka till 2 repliker. Hela förloppet 2 → 3 → 2 verifierades.
- Bevis:
V7-hpa-before-load.png
V7-hpa-scaled-down.png
V7-hpa-scaled-up.png

## V8 – Release
- Krav-ID: V8
- Datum/tid: 27 nov, 28 nov, 29 nov,
- Kommando:
podman build -t localhost/the-wall:v2 .
podman tag localhost/the-wall:v2 quay.io/tammye/the-wall:v2
podman push quay.io/tammye/the-wall:v2
oc set image deployment/wall-web wall-web=quay.io/tammye/the-wall:v2
oc rollout status deployment/wall-web
oc rollout history deployment/wall-web
oc rollout history deployment/wall-web --revision=4
Image-referenser:
V1: quay.io/tammye/the-wall:v1
V2: quay.io/tammye/the-wall:v2
Image ID:
V1: 926ae6522cae
V2: 9d505466a539
- Förväntat resultat: En separat V2-image byggs och publiceras till Quay. Deployment uppdateras kontrollerat till V2 utan att befintlig meddelandedata förloras.
- Faktiskt resultat: V2-imagen byggdes framgångsrikt och publicerades till Quay. OKD Deployment uppdaterades och utrullningen slutfördes med resultatet successfully rolled out. Deployment skapade revision 4, vilken verifierades använda quay.io/tammye/the-wall:v2. Den nya lila designen och V2-markeringen visades i webbapplikationen. Databasen var ansluten och 6 tidigare meddelanden fanns kvar.
- Bevis:
docs/evidence/v2-sourcre-diff.txt
V8-The-wall-v2.png
V8-failed-rollout.png
V8-rollout-sucess

## V9 – Incidenter
- Krav-ID: V9
- Datum/tid: 28 nov, 29 nov
- Kommando:
oc get svc wall-db -o yaml
oc get endpoints wall-db
oc get pods --show-labels
oc edit svc wall-db
oc get pods
oc port-forward pod/wall-web-857f94cf65-8pq4b 8080:8080
Invoke-WebRequest http://localhost:8080/health -UseBasicParsing
curl.exe -i http://localhost:8080/
oc edit svc wall-db
oc get endpoints wall-db
- Förväntat resultat: 
Incident 1: En felaktig Service-selector ska göra att databastjänsten tappar kontakten med PostgreSQL. Webbprocesserna ska fortsätta köra, men webb-Podarnas readiness ska påverkas. /health ska svara HTTP 200 medan databasberoende anrop ska ge HTTP 503. Efter återställning ska applikationen fungera normalt igen.
- Faktiskt resultat: Incident 1 genomfördes framgångsrikt. Databasens Service fick inga endpoints efter att selectorn ändrades till fel label. Databaspodden fortsatte vara Running 1/1. Båda webb-Pods fortsatte köra men blev 0/1 Ready, utan några omstarter (restartCount 0). Direkt anrop till /health via port-forward gav HTTP 200 OK. Anrop till startsidan / gav HTTP 503 Service Unavailable med meddelandet Database unavailable. Service-selectorn återställdes därefter. Databasens endpoint återkom och webb-Podarna blev Ready igen. Applikationens funktion verifierades efter återställningen.

Incident 2: 
Förväntat resultat: När webbens DB_NAME ändras till ett obefintligt databasnamn ska applikationen misslyckas med databasinitialiseringen. Uppstartsflödet ska påverkas och Kubernetes ska försöka starta om containern.
Faktiskt resultat: ConfigMap wall-web-config ändrades till DB_NAME: nonexistent_db. Efter en omstart av Deployment läste den nya webbcontainern in den felaktiga konfigurationen.
Gunicorn startade masterprocessen, men workern misslyckades när Flask-applikationen laddades. Funktionen initialize() försökte ansluta till PostgreSQL 30 gånger. Samtliga försök misslyckades med felet FATAL: database "nonexistent_db" does not exist.
Efter 30 misslyckade försök kastades RuntimeError: Database could not be initialized. Gunicorn rapporterade Worker failed to boot. Kubernetes registrerade även misslyckade startup probes och började starta om containern. Podden blev inte Ready och restartCount ökade. ConfigMap återställdes till DB_NAME: walldb och Deployment startades om. Utrullningen slutfördes framgångsrikt. Båda webb-Podarna blev Ready (1/1) utan omstarter i de nya instanserna. Health-check via applikationens Route gav HTTP 200 med status ok.
Tidigare meddelanden fanns kvar och ett nytt meddelande kunde publiceras efter återställningen.

- Bevis:
V9-incident-1-database-503.png
V9-incident-1-health-200.png
V9-incident-1-service-no-endpoints.png
V9-incident-1-web-pods-not-ready.png
V9-incident-2-health-check-recovery.png
V9-incident-2-previous-logs.png
V9-incident-2-recovery-pods-ready.png
V9-incident-2-wrong-db.png

## V10 – Återskapande
- Krav-ID: V10
- Datum/tid: 29 nov
- Kommando:
oc scale deployment/wall-web --replicas=0
oc delete deployment wall-web
oc delete deployment wall-db
oc delete service wall-web
oc apply -f manifests/wall-db-deployment.yaml
oc apply -f manifests/hpa-wall.yaml
- Förväntat resultat: Applikationens Deployments och Services ska kunna återskapas med befintlig Secret och PVC. Databasen ska återansluta till den befintliga lagringen och tidigare meddelanden ska finnas kvar. Webbapplikationen ska starta med två tillgängliga repliker. Nya meddelanden ska kunna publiceras och sparas efter återställningen.
- Faktiskt resultat: Återställningen genomfördes framgångsrikt. Webbapplikationens och databasens Deployments samt Services togs bort och återskapades från befintliga manifest.
Den befintliga PVC:n wall-db-data behölls med status Bound, kapacitet 1Gi och samma underliggande volym. Den befintliga Secret wall-db-secret behölls.
Databaspodden startade med status Running och webbapplikationen startade med två Pods, båda med status Running och Ready 1/1.
HPA wall-web-hpa återskapades med minsta två och maximalt tre repliker. Autoskalningen visade två repliker efter återställningen.
Applikationen var tillgänglig via befintlig HTTPS Route. Tidigare meddelanden fanns kvar och ett nytt meddelande kunde publiceras och sparas efter återställningen.
Resultatet verifierade att applikationens resurser kunde återskapas utan att den befintliga databasinformationen förlorades.
- Bevis:
V10-full-resources-back.png
V10-scaled-down.png
V10-the-wall-after-recreation.png
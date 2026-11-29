## Ändringslogg – The Wall

## 2026-11-19 – Gunicorn-konfiguration

Ändrat Containerfile för att uttryckligen ange --workers 1.
Börjar med en worker för att hålla konfigurationen enkel och kunna utvärdera behovet av fler workers senare.
Verifierat genom lyckad byggning av image och uppstart av Gunicorn.

## 2026-11-19 – Databasinitiering vid Gunicorn-start

Flyttat anropet till initialize() utanför if __name__ == "__main__":.
Syftet är att säkerställa att databasen initieras även när Gunicorn importerar Flask-appen via app:app. 
app.run() ligger kvar inuti if-blocket eftersom Gunicorn hanterar webbservern.
Verifierat genom lyckad uppstart med Gunicorn och PostgreSQL. Loggen visade Database initialized och webbappen kunde spara och visa meddelanden.

## 2026-11-24 – Felsökning och korrigering av PostgreSQL-probes

Problem:
PostgreSQL-loggarna visade upprepade felmeddelanden:

FATAL: database "walluser" does not exist

Orsak:
De tre hälsokontrollerna (readinessProbe, livenessProbe och startupProbe) använde pg_isready -U $POSTGRES_USER utan att ange databasnamn. Därför försökte kontrollen använda användarnamnet som databasnamn.

Åtgärd:
Samtliga tre probes uppdaterades till:
pg_isready -d $POSTGRES_DB -U $POSTGRES_USER
Deploymenten applicerades på nytt i OKD.

Verifiering:

PostgreSQL startade och blev redo att ta emot anslutningar.
De tidigare återkommande FATAL-meddelandena syntes inte längre i loggarna.
Databasen behöll befintlig data.
The Wall fungerade via HTTPS.
Det gick att publicera och läsa meddelanden.
Databas-Podden var Running och Ready 1/1.

Resultat: Problemet verkar löst efter korrigeringen av probes.
Ändringslogg – The Wall

Ändring 1 – Säker hantering av databaslösenord

Ursprunglig lösning:
Applikationen använde wallpass som standardvärde om miljövariabeln DB_PASSWORD saknades.

Planerad ändring:
Ta bort det hårdkodade standardlösenordet och kräva att DB_PASSWORD anges via miljökonfiguration.

Motivering:
Undvika att applikationen startar med ett känt standardlösenord och möjliggöra säker lösenordshantering via OKD Secrets.

Verifiering:
Kontrollera att applikationen kan ansluta med rätt Secret och att uppstarten misslyckas på ett tydligt sätt om lösenord saknas eller är felaktigt.
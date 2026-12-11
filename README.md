# Mitgliederverwaltung FJ Genossenschaft

[![Prüfung](https://github.com/DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft/actions/workflows/pruefung.yml/badge.svg)](https://github.com/DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft/actions/workflows/pruefung.yml)

Schulprojekt DAPM · HBLFA Francisco Josephinum Wieselburg · 30.11.2026 bis 26.3.2027

Webanwendung in C# (.NET 10, ASP.NET Core mit Blazor, SQLite), mit der die FJ Genossenschaft
Ein- und Austritte, Geschäftsanteile, Auswertungen für die Revision, Mitgliederinfos mit Kalender
und Geschenkkorb-Bestellungen verwaltet.

> **Stand:** AP-01 Grundgerüst. Die Anwendung startet, alle Seiten sind noch Platzhalter.

## Wo steht was?

| Was | Wo |
|---|---|
| Backlog (Arbeitspakete, Aufgaben, Fehler) | [Issues](https://github.com/DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft/issues) |
| Gesamtsicht über alle Pakete, Aufgaben und offenen Punkte, Zeitplan | [docs/BACKLOG.md](docs/BACKLOG.md) |
| Dashboard mit Diagrammen (Excel, aus den Issues erzeugt) | [docs/FJG_Backlog.xlsx](docs/FJG_Backlog.xlsx) |
| Was als Nächstes dran ist | [Issues nach Milestone](https://github.com/DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft/milestones?direction=asc&sort=due_date) |
| Offene Fragen an Genossenschaft, Lehrkraft, Schul-IT | [Issues mit `typ:offener-punkt`](https://github.com/DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft/issues?q=is%3Aopen+label%3Atyp%3Aoffener-punkt) |
| Anforderungen F-01 bis F-44, N-01 bis N-08, S-01 bis S-10 | [docs/ANFORDERUNGEN.md](docs/ANFORDERUNGEN.md) |
| Testfälle T-01 bis T-22 | [docs/TESTFAELLE.md](docs/TESTFAELLE.md) |
| Wie wir arbeiten (Branches, Pull Requests, Review) | [docs/ARBEITSWEISE.md](docs/ARBEITSWEISE.md) |

Der Projektplan selbst (Word-Dokument) wird außerhalb von GitHub gepflegt. Ändert sich dort etwas
an Anforderungen, Paketen oder Terminen, wird es per Pull Request auch hier nachgezogen.

## Termine

| Datum | Termin | Milestone |
|---|---|---|
| 11.12.2026 | Plan freigegeben | Plan freigegeben |
| 12.2.2027 | Zwischenstand bei Gabriele Hofmarcher (Import, Ein- und Austritte, Ausgetretene) | Zwischenstand Hofmarcher |
| 12.3.2027 | Vorabnahme mit allen Funktionen | Vorabnahme Hofmarcher |
| 19.3.2027 | Abnahme (letzter Schultag vor Ostern) | Abnahme |
| 26.3.2027 | Projektende: Dokumentation und Präsentation | Projektende |

## Team

| Person | Rolle | Prüft Pull Requests von |
|---|---|---|
| Magdalena Stangl | Projektleitung, Entwicklung | Gobly-Heigl, Bsteh, Teufl, Kerschbaumer |
| Thomas Gobly-Heigl | Entwicklung | Stangl |
| Lukas Bsteh | Mitarbeit, Test | Stangl |
| Dominik Teufl | Mitarbeit, Test | Stangl |
| Dion Kerschbaumer | Mitarbeit, Test | – |

Fachliche Entscheidungen und Abnahme: Gabriele Hofmarcher (FJ Genossenschaft).
Plan besprochen und genehmigt von: Thomas Riegler.

## Starten

Voraussetzung: [.NET SDK 10](https://dotnet.microsoft.com/download/dotnet/10.0).

```
dotnet build
dotnet test
dotnet run --project src/Genossenschaft.Web
```

Danach im Browser http://localhost:5251 öffnen.

Vor jedem Push dieselben Schritte wie die automatische Prüfung auf GitHub
(`.github/workflows/pruefung.yml`, läuft bei jedem Pull Request und jedem Push auf `main`):

```
dotnet build
dotnet test
dotnet format --verify-no-changes
```

Meldet `dotnet format` etwas, behebt `dotnet format` (ohne Zusatz) es automatisch.

| Projekt | Inhalt |
|---|---|
| `src/Genossenschaft.Web` | Blazor-Seiten, Layout mit Seitenleiste, Start der Anwendung (`Program.cs`) |
| `src/Genossenschaft.Core` | Fachlogik ohne Oberfläche und Datenbank (Import, IBAN, Mitgliedschaft, Revision) |
| `src/Genossenschaft.Data` | Datenbank: DbContext, Tabellen, Migrationen |
| `tests/Genossenschaft.Tests` | Automatische Tests (xUnit, bUnit) |

**Geheimnisse (N-06):** Mail-Passwort und Push-Schlüssel kommen nie in den Code. Dazu
`src/Genossenschaft.Web/appsettings.Local.Beispiel.json` nach `appsettings.Local.json` (gleicher Ordner)
kopieren und ausfüllen. `appsettings.Local.json` ist in der `.gitignore` gesperrt und überschreibt die
Werte aus `appsettings.json`.

## Datenbank

SQLite über Entity Framework Core. Die Datei liegt standardmäßig unter
`src/Genossenschaft.Web/Daten/genossenschaft.db` (einstellbar in `appsettings.json` unter
`ConnectionStrings:Genossenschaft`, ein relativer Pfad bezieht sich auf den Ordner der Anwendung).
Beim Start legt die Anwendung die Datei an und wendet alle fehlenden Migrationen an.
Die Datei ist in der `.gitignore` gesperrt (`*.db`).

Tabelle geändert? Dann eine Migration anlegen (das Werkzeug `dotnet-ef` ist im Repository eingetragen):

```
dotnet tool restore
dotnet ef migrations add <NameDerAenderung> --project src/Genossenschaft.Data --startup-project src/Genossenschaft.Web --output-dir Migrationen
```

Ein Test schlägt fehl, wenn das Modell geändert, aber keine Migration angelegt wurde.

## Beispieldaten

Im Ordner `Testdaten/` liegen **erfundene** Klassenlisten im Aufbau aus F-01 (Zeile 1: Klasse, Schuljahr,
Schüleranzahl; Zeile 3: Kopfzeile „Nr“ und „Zu- und Vorname“; darunter eine Zeile pro Person):

| Datei | Inhalt |
|---|---|
| `Klassenliste_1IT26_2026-27.xlsx` | 28 Personen, eine mit „ - R“ (Testfall T-01) |
| `Klassenliste_2IT26_2027-28.xlsx` | dieselbe Klasse ein Jahr später, eine Person fehlt (Testfall T-15) |
| `Klassenliste_2LWB25_2026-27.xlsx`, `Klassenliste_3IT24_2026-27.xlsx` | weitere Klassen, teils mit „ - R“ |

Die Namen sind zufällig aus häufigen Vor- und Nachnamen zusammengesetzt. Neu erzeugen
(gleicher Startwert, daher immer dieselben Personen):

```
dotnet run --project tools/Beispieldaten
```

## Datenschutz

Echte Klassenlisten, Mitgliederdaten und die Datenbankdatei kommen **nie** ins Repository.
Zum Entwickeln und Testen gibt es nur erfundene Beispieldaten. Siehe [docs/ARBEITSWEISE.md](docs/ARBEITSWEISE.md#datenschutz-im-repository).

# Backlog

Übersicht über alle Arbeitspakete, Aufgaben und offenen Punkte aus dem Projektplan (Stand **11.12.2026**, mit den Antworten der Genossenschaft vom 11.12.).
Gearbeitet wird mit den [Issues](https://github.com/DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft/issues); diese Datei ist die Gesamtsicht zum Nachschlagen und wird bei jeder Änderung am Plan oder an den Issues mit nachgezogen.

- **15 Arbeitspakete** (AP-00 bis AP-14), **48 Aufgaben** (je Aufgabe ein Pull Request), **25 offene Punkte** (O-01 bis O-25, davon 5 geklärt)
- **40 Muss-** und **4 Kann-Anforderungen** (F-01 bis F-44), N-01 bis N-08, S-01 bis S-10, Testfälle T-01 bis T-22
- `neu` = gibt es im Plan, aber noch nicht als Issue. `geändert` = Issue existiert, Titel oder Inhalt muss an den Plan angepasst werden.

Wie Labels, Milestones und Abhängigkeiten funktionieren: [ARBEITSWEISE.md](ARBEITSWEISE.md#backlog).

## Überblick

| AP | Issue | Titel | Zeitraum | Milestone | Braucht | Offene Punkte |
|---|---|---|---|---|---|---|
| AP-00 | #1 | Vorbereitung | 30.11.–11.12.2026 | Plan freigegeben | – | O-09, O-12, O-19 |
| AP-01 | #2 | Grundgerüst | 7.12.–18.12.2026 | Zwischenstand Hofmarcher | AP-00 | – |
| AP-02 | #3 | Anmeldung und Rollen (F-21, F-22) | 14.12.2026–15.1.2027 | Zwischenstand Hofmarcher | AP-01 | O-16 |
| AP-03 | #4 | Personen und Klassenlisten-Import (F-01 bis F-06, F-15, F-36) | 7.1.–22.1.2027 | Zwischenstand Hofmarcher | AP-02 | – |
| AP-04 | #5 `geändert` | Mitgliedschaft und Geschäftsanteil (F-07 bis F-12, F-14, F-43, F-44) | 18.1.–12.2.2027 | Zwischenstand Hofmarcher | AP-03 | O-05, O-11, O-15, O-22, O-23, O-24, O-25 |
| AP-05 | #6 | Listen, Filter und Excel (F-13, F-16, F-17) | 25.1.–12.2.2027 | Zwischenstand Hofmarcher | AP-04 | – |
| AP-06 | #7 `geändert` | Revision (F-18 bis F-20) | 15.2.–26.2.2027 | Vorabnahme Hofmarcher | AP-04 | – (O-06, O-07 geklärt) |
| AP-07 | #8 | Mitgliederzugang und E-Mail (F-23, F-24) | 15.2.–26.2.2027 | Vorabnahme Hofmarcher | AP-02, AP-04 | O-10, O-14 |
| AP-08 | #9 | Nachrichten (F-25, F-26) | 1.3.–5.3.2027 | Vorabnahme Hofmarcher | AP-07 | O-21 |
| AP-09 | #10 | Push und installierbare Web-App (F-27) | 1.3.–5.3.2027 | Vorabnahme Hofmarcher | AP-08 | – |
| AP-10 | #11 | Kalender und Erinnerungen (F-28 bis F-30) | 1.3.–11.3.2027 | Vorabnahme Hofmarcher | AP-08, AP-09 | – |
| AP-11 | #12 | Geschenkkörbe (F-31 bis F-35) | 11.1.–19.2.2027 | Vorabnahme Hofmarcher | AP-02 (E-Mails: AP-07) | – |
| AP-12 | #13 | MCP-Schnittstelle (F-37 bis F-42) | 22.2.–5.3.2027 | Vorabnahme Hofmarcher | AP-02, AP-06, AP-08 | O-19, O-20 |
| AP-13 | #14 | Sicherheit, Datenschutz, Schulserver (S-01, S-02, S-04 bis S-10) | 22.2.–11.3.2027 | Vorabnahme Hofmarcher | AP-07 | O-02, O-17, O-18, O-20, O-22 |
| AP-14 | #15 | Testphase, Vorabnahme, Abnahme, Dokumentation | 8.3.–26.3.2027 | Projektende | AP-13 | O-13 |

## Arbeitspakete und Aufgaben

### AP-00 Vorbereitung (#1)

Plan mit der Lehrkraft besprechen und freigeben, offene Punkte mit Gabriele Hofmarcher klären, Skizze jeder Seite, Repository, Project-Board und Issues anlegen.
**Fertig, wenn:** die Lehrkraft den Plan freigegeben hat und O-09 beantwortet ist.

Keine Unter-Issues; Doku und Repo-Pflege laufen über Branches `ap00-…`.

### AP-01 Grundgerüst (#2)

**Fertig, wenn:** eine leere Anwendung bei allen startet und die Prüfung auf GitHub grün ist.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-01.1 | #37 | Solution und Layout | N-01, N-06 | `ap01-1-solution-und-layout` |
| AP-01.2 | #38 | Datenbank und Migration | – | `ap01-2-datenbank-und-migration` |
| AP-01.3 | #39 | GitHub Actions | N-08 | `ap01-3-github-actions` |
| AP-01.4 | #40 | Beispieldaten | – | `ap01-4-beispieldaten` |

### AP-02 Anmeldung und Rollen (#3)

**Fertig, wenn:** ein Mitarbeitskonto keine Admin-Seite öffnen kann (automatischer Test). Testfall T-10.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-02.1 | #41 | Identity und Rollen | F-21, N-04 | `ap02-1-identity-und-rollen` |
| AP-02.2 | #42 | Anmeldeseite und Seitenschutz | F-21, N-03 | `ap02-2-anmeldeseite-und-seitenschutz` |
| AP-02.3 | #43 | Seite Zugänge | F-22 | `ap02-3-seite-zugaenge` |

### AP-03 Personen und Klassenlisten-Import (#4)

**Fertig, wenn:** die echte Klassenliste 1IT26 fehlerfrei importiert wird, ein zweiter Import keine Doppelten erzeugt und ein Repetent als „prüfen“ markiert wird. Testfälle T-01, T-15, T-16.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-03.1 | #44 | Tabellen und Migration | F-03, F-15 | `ap03-1-tabellen-und-migration` |
| AP-03.2 | #45 | Import-Logik mit Tests | F-01 bis F-05, F-36 | `ap03-2-import-logik-mit-tests` |
| AP-03.3 | #46 | Import-Seite mit Vorschau | F-04, F-05, F-36 | `ap03-3-import-seite-mit-vorschau` |
| AP-03.4 | #47 | Personenliste und Detailseite | F-06, F-15 | `ap03-4-personenliste-und-detailseite` |

### AP-04 Mitgliedschaft und Geschäftsanteil (#5) `geändert`

Beitritt mit allen Angaben der Beitrittserklärung, Vorstandsbeschluss und Eintragung ins Mitgliederregister, Mitgliedsnummer, Einzahlung (bar oder Abbuchung), Austrittserklärung mit berechnetem Wirksamkeitsdatum (Frist Ende Februar), Schlüsselkaution, Generalversammlung mit Beschluss- und Auszahlungsliste, Rückzahlung, IBAN-Prüfung, Schuljahresabschluss mit Erinnerung an die Austrittserklärung.
**Fertig, wenn:** der ganze Weg Beitrittserklärung → Vorstandsbeschluss → Einzahlung → Austrittserklärung → Generalversammlung → Rückzahlung für eine Person und für einen ganzen Jahrgang funktioniert. Testfälle T-02, T-03, T-04, T-19, T-20, T-21.
**Braucht:** AP-03, O-11, O-22, O-23, O-24. Jetzt **5** statt 4 Pull Requests.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-04.1 | #48 `geändert` | Tabellen Mitgliedschaft, Anteil, Generalversammlung, Schlüsselkaution | F-07 bis F-10, F-43, F-44 | `ap04-1-tabellen-mitgliedschaft` |
| AP-04.2 | #49 `geändert` | Beitritt mit Vorstandsbeschluss und Einzahlung | F-07, F-08, F-09, F-14, S-10 | `ap04-2-beitritt-und-einzahlung` |
| AP-04.3 | #50 `geändert` | Austritt mit Wirksamkeitsdatum | F-10, F-44 | `ap04-3-austritt-mit-wirksamkeitsdatum` |
| AP-04.4 | `neu` | Generalversammlung, Auszahlung und Rückzahlung | F-12, F-43, F-44 | `ap04-4-generalversammlung-und-rueckzahlung` |
| AP-04.5 | #51 `geändert` | Schuljahresabschluss | F-11 | `ap04-5-schuljahresabschluss` |

### AP-05 Listen, Filter und Excel (#6)

**Fertig, wenn:** die Ausgetretenen-Liste als Excel direkt für die Überweisung verwendbar ist (Prüfung durch Hofmarcher). Testfall T-03.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-05.1 | #52 | Filter und Sortierung | F-16, N-02 | `ap05-1-filter-und-sortierung` |
| AP-05.2 | #53 `geändert` | Liste der Ausgetretenen (jetzt mit BIC) | F-13, N-05 | `ap05-2-liste-der-ausgetretenen` |
| AP-05.3 | #54 | Excel-Exporte | F-13, F-17 | `ap05-3-excel-exporte` |

### AP-06 Revision (#7) `geändert`

Verzeichnis über Zu- und Abgänge an Mitgliedern für das Geschäftsjahr (1.4. bis 31.3.), Mitgliederstand zum Stichtag, Aufschlüsselung nach Jahrgang und Klasse, Gegenrechnung, Export als Excel und PDF.
**Fertig, wenn:** Testdaten mit bekannten Zahlen die richtigen Ergebnisse liefern und die Gegenrechnung aufgeht. Testfälle T-05, T-22.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-06.1 | #55 | Berechnung mit Tests | F-18, F-19 | `ap06-1-berechnung-mit-tests` |
| AP-06.2 | #56 | Seite Revision | F-18, F-19 | `ap06-2-seite-revision` |
| AP-06.3 | #57 `geändert` | Export (Excel und PDF) | F-20 | `ap06-3-export` |

### AP-07 Mitgliederzugang und E-Mail (#8)

**Fertig, wenn:** ein Mitglied über den Link sein Konto aktiviert und nur die eigenen Daten sieht (automatischer Test). Testfall T-06.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-07.1 | #58 | E-Mail-Versand | N-06 | `ap07-1-e-mail-versand` |
| AP-07.2 | #59 | Einladung und Passwort setzen | F-23 | `ap07-2-einladung-und-passwort-setzen` |
| AP-07.3 | #60 | Mein Bereich | F-24 | `ap07-3-mein-bereich` |

### AP-08 Nachrichten (#9)

Testfall T-07.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-08.1 | #61 | Nachrichten verwalten | F-25 | `ap08-1-nachrichten-verwalten` |
| AP-08.2 | #62 | Nachrichtenfeld | F-25 | `ap08-2-nachrichtenfeld` |
| AP-08.3 | #63 | E-Mail-Versand der Nachrichten | F-26 | `ap08-3-e-mail-versand-der-nachrichten` |

### AP-09 Push und installierbare Web-App (#10)

**Fertig, wenn:** eine Nachricht auf einem Android-Handy und am PC ankommt. Testfall T-07.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-09.1 | #64 | Manifest und Service Worker | F-27 | `ap09-1-manifest-und-service-worker` |
| AP-09.2 | #65 | Push-Abo speichern | F-27 | `ap09-2-push-abo-speichern` |
| AP-09.3 | #66 | Push-Versand | F-27 | `ap09-3-push-versand` |

### AP-10 Kalender und Erinnerungen (#11)

Testfall T-08.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-10.1 | #67 | Termine verwalten | F-28 | `ap10-1-termine-verwalten` |
| AP-10.2 | #68 | Kalenderansicht | F-28 | `ap10-2-kalenderansicht` |
| AP-10.3 | #69 | Erinnerungen | F-29 | `ap10-3-erinnerungen` |
| AP-10.4 | #70 | .ics-Download (Kann) | F-30 | `ap10-4-ics-download` |

### AP-11 Geschenkkörbe (#12)

Fast unabhängig, gut für Teammitglieder mit wenig Zeit (`good first issue`). Läuft parallel zu AP-04 bis AP-10. Testfall T-09.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-11.1 | #71 | Körbe verwalten | F-33 | `ap11-1-koerbe-verwalten` |
| AP-11.2 | #72 | Öffentliche Seite und Bestellformular | F-31, F-32 | `ap11-2-oeffentliche-seite-und-bestellformular` |
| AP-11.3 | #73 | Bestellübersicht und Excel | F-34, F-35 | `ap11-3-bestelluebersicht-und-excel` |

### AP-12 MCP-Schnittstelle (#13)

**Fertig, wenn:** ein MCP-Client mit einem Mitarbeitsschlüssel den Mitgliederstand von IT26 abfragen kann, dabei keine IBAN, keine Legitimations- und keine Kontaktdaten bekommt (automatischer Test) und jeder Aufruf im Protokoll steht. Testfälle T-17, T-18.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-12.1 | #74 | MCP-Server und Zugangsschlüssel | F-37, F-38 | `ap12-1-mcp-server-und-zugangsschluessel` |
| AP-12.2 | #75 `geändert` | Werkzeuge Personen und Mitgliederstand | F-39, F-41 | `ap12-2-werkzeuge-personen-und-mitgliederstand` |
| AP-12.3 | #76 `geändert` | Werkzeuge Revision, Anteile, Termine, Bestellungen | F-39, F-41 | `ap12-3-werkzeuge-revision-anteile-termine` |
| AP-12.4 | #77 | Protokoll und Seite MCP-Zugänge | F-38, F-42 | `ap12-4-protokoll-und-seite-mcp-zugaenge` |
| AP-12.5 | #78 | Entwurfs-Werkzeuge (Kann) | F-40 | `ap12-5-entwurfs-werkzeuge` |

### AP-13 Sicherheit, Datenschutz, Schulserver (#14)

**Fertig, wenn:** die Anwendung auf dem Schulserver über HTTPS läuft, eine Sicherung erfolgreich wiederhergestellt wurde und die Genossenschaft die Datenschutzinformation freigegeben hat. Testfälle T-11 bis T-14.
Klärung mit Schul-IT und Genossenschaft beginnt schon im Jänner.

| Aufgabe | Issue | Titel | Anforderungen | Branch |
|---|---|---|---|---|
| AP-13.1 | #79 | Konfiguration für Server und HTTPS | S-01, S-02, S-09 | `ap13-1-server-und-https` |
| AP-13.2 | #80 | Kontosperre und Anmeldeprotokoll | S-08 | `ap13-2-kontosperre-und-anmeldeprotokoll` |
| AP-13.3 | #81 | Löschfristen | S-06 | `ap13-3-loeschfristen` |
| AP-13.4 | #82 | Datensicherung und Wiederherstellung | S-07 | `ap13-4-datensicherung` |
| AP-13.5 | #83 `geändert` | Datenschutzinformation und Einwilligung | S-04, S-05, S-10 | `ap13-5-datenschutz-und-einwilligung` |

### AP-14 Testphase, Vorabnahme, Abnahme, Dokumentation (#15)

Alle Testfälle durchspielen und Fehler beheben, Vorabnahme am 12.3.2027, Abnahme am 19.3.2027, Anleitung für die Verwaltung, README für die Installation, Präsentation. Projektende 26.3.2027.
Testen: Bsteh, Teufl, Kerschbaumer, zusätzlich laufend nach jedem Paket.

## Offene Punkte

| Nr. | Issue | Frage (kurz) | Klärt | Bis | Betrifft | Status |
|---|---|---|---|---|---|---|
| O-01 | #16 | Angaben auf der Beitrittserklärung | Stangl mit Hofmarcher | – | F-07, AP-04 | **geklärt**: Formular liegt vor, Felder siehe F-07 |
| O-02 | #17 | Daten der Erziehungsberechtigten bei Minderjährigen? | Hofmarcher | 15.1.2027 | F-07, S-05 | offen |
| O-03 | #18 | Ablauf der Rückzahlung | Hofmarcher | – | F-10, F-12, AP-04 | **geklärt**: nur mit Austrittserklärung, Frist Ende Februar, Beschluss GV im Mai, Überweisung Ende Mai/Anfang Juni |
| O-04 | #19 | Jahrgang = Klasse ohne Schulstufe? | Stangl | – | F-03, AP-03 | **geklärt** (geschlossen) |
| O-05 | #20 | Format der Mitgliedsnummer | Hofmarcher | 18.12.2026 | F-08 | offen |
| O-06 | #21 `geändert` | Geschäftsjahr und Stichtag | Hofmarcher | – | F-19, AP-06 | **geklärt**: 1.4. bis 31.3., Stichtag 31.3., Revision Anfang Mai |
| O-07 | #22 `geändert` | Was verlangt der Revisionsverband? | Hofmarcher | – | F-20, AP-06 | **geklärt**: nur das Verzeichnis über Zu- und Abgänge kommt aus der Anwendung |
| O-08 | #23 | Bestehende Mitgliederdaten | Hofmarcher | 15.1.2027 | Import Altdaten | offen |
| O-09 | #24 | Was darf die Rolle Mitarbeit sehen? | Hofmarcher, Lehrkraft | 18.12.2026 | Kapitel 4 | offen |
| O-10 | #25 | Mailversand über genossenschaft@josephinum.at (SMTP) | Stangl mit Schul-IT | 18.12.2026 | AP-07 | offen |
| O-11 | #26 `geändert` | Schulabschluss: Erklärung bis Ende Februar des letzten Schuljahres? Was mit Absolventen ohne Erklärung? | Hofmarcher | 15.1.2027 | F-11, AP-04 | in Klärung |
| O-12 | #27 | Blazor freigegeben? | Stangl mit Lehrkraft | 18.12.2026 | Kapitel 8 | offen |
| O-13 | #28 | Uhrzeit und Ort für 12.2., 12.3., 19.3. | Stangl mit Hofmarcher | 18.12.2026 | Kapitel 11 | in Klärung |
| O-14 | #29 `geändert` | Welche eigenen Daten dürfen Mitglieder ändern? Zugang nach Austritt bis zur Rückzahlung aktiv? | Hofmarcher | 18.12.2026 | F-24 | offen |
| O-15 | #30 | Wiedereintritt nach Austritt möglich? | Hofmarcher | 18.12.2026 | Kapitel 6 | offen |
| O-16 | #31 | Wer gehört zum Vorstand (Konto mit Vollzugriff)? | Hofmarcher | 18.12.2026 | AP-02 | offen |
| O-17 | #32 | Windows-Server mit HTTPS bis Ende Februar? | Stangl mit Schul-IT | 15.1.2027 | S-01, S-02, S-07, AP-13 | offen |
| O-18 | #33 | Verantwortliche Stelle, Löschfristen, Freigabe Datenschutzinformation | Hofmarcher | 15.1.2027 | S-04 bis S-06, AP-13 | offen |
| O-19 | #34 | Wofür MCP, mit welchem KI-Assistenten? | Stangl mit Lehrkraft | 18.12.2026 | F-37 bis F-40, AP-12 | offen |
| O-20 | #35 | Dürfen Namen an KI-Dienste gehen, oder nur Zahlen? | Hofmarcher, Schule | 15.1.2027 | F-39, F-41, S-09 | offen |
| O-21 | #36 | Welcher Newsletter-Dienst? | Team | 15.1.2027 | F-25 | offen |
| O-22 | `neu` | Legitimationsdaten in der Anwendung speichern, oder genügt das Papierformular? | Hofmarcher | 15.1.2027 | F-07, S-10 | offen |
| O-23 | `neu` | Weiterhin nur ein Anteil pro Mitglied, oder mehrere Anteile und Nachzeichnen verwalten? | Hofmarcher | 18.12.2026 | F-09, AP-04 | offen |
| O-24 | `neu` | Schlüsselkaution: wer, wie hoch, wann bezahlt, in der Anwendung verwalten? | Hofmarcher | 15.1.2027 | F-44, AP-04 | offen |
| O-25 | `neu` | Frist Ende Februar: Eingangs- oder Unterschriftsdatum? Im Schaltjahr bis 29.2.? | Hofmarcher | 15.1.2027 | F-10 | offen |

## Änderungen gegenüber dem Stand vom 27.11.2026

Was sich durch die Antworten der Genossenschaft vom 11.12.2026 (Quelle G) und die Formulare (Quelle B) geändert hat. Diese Punkte müssen noch in den Issues nachgezogen werden.

**Neue Issues**

- AP-04.4 *Generalversammlung, Auszahlung und Rückzahlung* (F-12, F-43, F-44), Unter-Issue von #5, Milestone Zwischenstand Hofmarcher
- O-22, O-23, O-24, O-25 (`typ:offener-punkt`, `klärt:hofmarcher`); O-22, O-23, O-24 als *blocked by* bei #5 eintragen, O-22 auch bei #14

**Geänderte Issues**

| Issue | Änderung |
|---|---|
| #5 AP-04 | Titel um F-43, F-44 ergänzen; Inhalt, „Fertig, wenn“ und Testfälle T-19 bis T-21 aus dem Plan; 5 statt 4 Pull Requests; Braucht O-11, O-22, O-23, O-24 |
| #48 AP-04.1 | Titel „Tabellen Mitgliedschaft, Anteil, Generalversammlung, Schlüsselkaution“ |
| #49 AP-04.2 | Titel „Beitritt mit Vorstandsbeschluss und Einzahlung“; F-07, F-08, F-09 neuer Text; S-10 dazu |
| #50 AP-04.3 | Titel „Austritt mit Wirksamkeitsdatum“; F-10 neuer Text, Schlüsselrückgabe (F-44); Rückzahlung wandert nach AP-04.4 |
| #51 AP-04.4 → AP-04.5 | umbenennen, Branch `ap04-5-schuljahresabschluss`; F-11 heißt jetzt Erinnerung statt automatischem Austritt |
| #53 AP-05.2 | F-13 mit BIC |
| #7 AP-06, #57 AP-06.3 | F-19 Geschäftsjahr 1.4.–31.3., F-20 Verzeichnis über Zu- und Abgänge als Excel und PDF; O-06, O-07 nicht mehr blockierend; T-22 |
| #75, #76 AP-12.2/12.3 | F-41: auch Legitimationsdaten nie über MCP |
| #14 AP-13, #83 AP-13.5 | S-10 Legitimationsdaten dazu, O-22 |
| #16, #18, #21, #22 | O-01, O-03, O-06, O-07 mit Antwort schließen |
| #26 O-11, #29 O-14 | Frage an den neuen Plan anpassen |

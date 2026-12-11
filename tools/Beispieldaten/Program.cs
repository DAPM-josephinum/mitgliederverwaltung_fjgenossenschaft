// Erzeugt erfundene Klassenlisten als Excel-Dateien im Ordner Testdaten (AP-01.4).
// Aufruf aus dem Hauptordner des Repositorys:
//     dotnet run --project tools/Beispieldaten
// Optional ein anderer Zielordner:
//     dotnet run --project tools/Beispieldaten -- C:\Temp\Testdaten
using Genossenschaft.Core.Beispieldaten;

var zielordner = args.Length > 0 ? args[0] : "Testdaten";
Directory.CreateDirectory(zielordner);

// Fester Startwert: Jeder Lauf erzeugt dieselben Personen.
var generator = new Beispieldatengenerator(startwert: 2026);

// 1IT26 mit 28 Personen wie in Testfall T-01.
var it26 = generator.ErzeugeKlasse("1IT26", "2026/27", 28);

var listen = new List<Klassenliste>
{
    it26,
    generator.ErzeugeKlasse("2LWB25", "2026/27", 24),
    generator.ErzeugeKlasse("3IT24", "2026/27", 26),
    // Dieselbe Klasse ein Jahr später, eine Person fehlt (Testfall T-15, F-05).
    Beispieldatengenerator.NaechstesSchuljahr(it26, "2IT26", "2027/28", fehlendeNr: 5),
};

foreach (var liste in listen)
{
    // Dateiname z. B. „Klassenliste_1IT26_2026-27.xlsx“ (kein Schrägstrich im Dateinamen).
    var datei = Path.Combine(zielordner, $"Klassenliste_{liste.Klasse}_{liste.Schuljahr.Replace('/', '-')}.xlsx");
    KlassenlisteExcel.Schreiben(liste, datei);
    Console.WriteLine($"{datei}: {liste.Schueler.Count} Personen, davon {liste.Schueler.Count(s => s.Repetent)} mit „ - R“");
}

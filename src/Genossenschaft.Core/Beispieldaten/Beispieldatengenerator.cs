using System.Globalization;

namespace Genossenschaft.Core.Beispieldaten;

/// <summary>
/// Erzeugt ERFUNDENE Personen und Klassenlisten zum Entwickeln und Testen.
/// Echte Schülerdaten kommen nie ins Repository (siehe docs/ARBEITSWEISE.md).
/// Vor- und Nachnamen werden zufällig aus häufigen Namen kombiniert.
/// </summary>
public class Beispieldatengenerator
{
    private static readonly string[] Vornamen =
    [
        "Anna", "Lena", "Sophie", "Marie", "Laura", "Julia", "Sarah", "Hannah", "Lea", "Katharina",
        "Theresa", "Magdalena", "Johanna", "Elena", "Valentina", "Paul", "Lukas", "Jakob", "David", "Felix",
        "Tobias", "Simon", "Elias", "Maximilian", "Florian", "Matthias", "Stefan", "Michael", "Jonas", "Leon",
        "Fabian", "Sebastian", "Daniel", "Philipp", "Johannes", "Moritz", "Benedikt", "Raphael", "Clemens", "Anton",
    ];

    private static readonly string[] Nachnamen =
    [
        "Gruber", "Huber", "Wagner", "Müller", "Pichler", "Steiner", "Moser", "Mayer", "Hofer", "Leitner",
        "Berger", "Fuchs", "Eder", "Fischer", "Schmid", "Winkler", "Weber", "Schwarz", "Maier", "Schneider",
        "Reiter", "Mayr", "Schmidt", "Wimmer", "Egger", "Brunner", "Lang", "Baumgartner", "Auer", "Binder",
        "Lechner", "Wolf", "Wallner", "Aigner", "Ebner", "Koller", "Lehner", "Haas", "Schuster", "Holzer",
    ];

    // Feste deutsche Sortierung, damit die Reihenfolge auf jedem Rechner gleich ist.
    private static readonly StringComparer Deutsch = StringComparer.Create(CultureInfo.GetCultureInfo("de-AT"), ignoreCase: false);

    private readonly Random zufall;

    /// <param name="startwert">
    /// Gleicher Startwert = gleiche Daten. So entstehen bei jedem Lauf dieselben Testdateien.
    /// </param>
    public Beispieldatengenerator(int startwert = 2026) => zufall = new Random(startwert);

    /// <summary>
    /// Erzeugt eine Klassenliste mit <paramref name="anzahl"/> erfundenen Personen,
    /// alphabetisch nach Zu- und Vorname sortiert und durchnummeriert.
    /// Etwa jede zehnte Person ist Repetent (Zusatz „ - R“).
    /// </summary>
    public Klassenliste ErzeugeKlasse(string klasse, string schuljahr, int anzahl)
    {
        // HashSet verhindert, dass derselbe Name zweimal in einer Klasse vorkommt.
        var namen = new HashSet<(string Nachname, string Vorname)>();
        while (namen.Count < anzahl)
        {
            namen.Add((Nachnamen[zufall.Next(Nachnamen.Length)], Vornamen[zufall.Next(Vornamen.Length)]));
        }

        var schueler = namen
            .OrderBy(n => n.Nachname, Deutsch)
            .ThenBy(n => n.Vorname, Deutsch)
            .Select((n, index) => new Schueler(index + 1, n.Nachname, n.Vorname, Repetent: zufall.Next(10) == 0))
            .ToList();

        return new Klassenliste(klasse, schuljahr, schueler);
    }

    /// <summary>
    /// Dieselbe Klasse ein Schuljahr später, z. B. 1IT26 (2026/27) → 2IT26 (2027/28).
    /// Die Person mit der Nummer <paramref name="fehlendeNr"/> fehlt (z. B. sitzen geblieben),
    /// damit sich F-05 (Person fehlt beim erneuten Hochladen) testen lässt.
    /// </summary>
    public static Klassenliste NaechstesSchuljahr(Klassenliste liste, string neueKlasse, string neuesSchuljahr, int fehlendeNr)
    {
        var schueler = liste.Schueler
            .Where(s => s.Nr != fehlendeNr)
            .Select((s, index) => s with { Nr = index + 1, Repetent = false })
            .ToList();

        return new Klassenliste(neueKlasse, neuesSchuljahr, schueler);
    }
}

namespace Genossenschaft.Core.Beispieldaten;

/// <summary>Eine Zeile der Klassenliste: laufende Nummer und Name wie in der Excel-Datei.</summary>
/// <param name="Nr">Laufende Nummer in der Klasse, beginnt bei 1.</param>
/// <param name="Nachname">Zuname</param>
/// <param name="Vorname">Vorname</param>
/// <param name="Repetent">true, wenn die Person die Klasse wiederholt („ - R“ hinter dem Namen, F-02).</param>
public record Schueler(int Nr, string Nachname, string Vorname, bool Repetent)
{
    /// <summary>Spalte „Zu- und Vorname“ wie in der echten Klassenliste, z. B. „Huber Anna - R“.</summary>
    public string ZuUndVorname => Repetent ? $"{Nachname} {Vorname} - R" : $"{Nachname} {Vorname}";
}

/// <summary>Eine Klassenliste wie in F-01 beschrieben: Klasse, Schuljahr und die Schülerinnen und Schüler.</summary>
/// <param name="Klasse">z. B. „1IT26“</param>
/// <param name="Schuljahr">z. B. „2026/27“</param>
/// <param name="Schueler">alle Personen der Klasse in der Reihenfolge der Liste</param>
public record Klassenliste(string Klasse, string Schuljahr, IReadOnlyList<Schueler> Schueler);

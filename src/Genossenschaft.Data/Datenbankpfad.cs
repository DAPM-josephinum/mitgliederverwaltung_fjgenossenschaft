using Microsoft.Data.Sqlite;

namespace Genossenschaft.Data;

/// <summary>
/// Macht aus der Verbindungszeichenfolge in appsettings.json eine mit vollständigem Pfad.
/// </summary>
public static class Datenbankpfad
{
    /// <summary>
    /// Ein relativer Pfad wie „Daten/genossenschaft.db“ wird an den Anwendungsordner angehängt.
    /// So hängt der Speicherort nicht davon ab, aus welchem Ordner die Anwendung gestartet wurde
    /// (wichtig für den Windows-Server, wo ein Dienst in C:\Windows\System32 startet).
    /// Der Ordner für die Datei wird angelegt, falls er noch nicht existiert.
    /// </summary>
    /// <param name="verbindung">z. B. „Data Source=Daten/genossenschaft.db“</param>
    /// <param name="anwendungsordner">Ordner, auf den sich relative Pfade beziehen</param>
    public static string MitVollstaendigemPfad(string verbindung, string anwendungsordner)
    {
        var builder = new SqliteConnectionStringBuilder(verbindung);

        // Spezialfall: Datenbank nur im Arbeitsspeicher (für Tests), kein Ordner nötig.
        if (builder.DataSource == ":memory:" || builder.Mode == SqliteOpenMode.Memory)
        {
            return verbindung;
        }

        var datei = Path.GetFullPath(builder.DataSource, anwendungsordner);
        Directory.CreateDirectory(Path.GetDirectoryName(datei)!);

        builder.DataSource = datei;
        return builder.ToString();
    }
}

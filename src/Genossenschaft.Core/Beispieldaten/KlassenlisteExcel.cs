using ClosedXML.Excel;

namespace Genossenschaft.Core.Beispieldaten;

/// <summary>
/// Schreibt eine Klassenliste als Excel-Datei im Aufbau aus F-01:
/// <code>
/// Zeile 1:  Klasse | Schuljahr | Schüleranzahl     z. B. 1IT26 | 2026/27 | 28
/// Zeile 2:  (leer)
/// Zeile 3:  Nr     | Zu- und Vorname               (Kopfzeile der Tabelle)
/// Zeile 4+: 1      | Auer Anna
/// </code>
/// </summary>
public static class KlassenlisteExcel
{
    /// <summary>Zeile, in der die Kopfzeile „Nr | Zu- und Vorname“ steht.</summary>
    public const int Kopfzeile = 3;

    public static void Schreiben(Klassenliste liste, Stream ziel)
    {
        using var mappe = new XLWorkbook();
        var blatt = mappe.Worksheets.Add(liste.Klasse);

        // Zeile 1: Klasse, Schuljahr, Schüleranzahl
        blatt.Cell(1, 1).Value = liste.Klasse;
        blatt.Cell(1, 2).Value = liste.Schuljahr;
        blatt.Cell(1, 3).Value = liste.Schueler.Count;
        blatt.Row(1).Style.Font.Bold = true;

        // Kopfzeile der Tabelle
        blatt.Cell(Kopfzeile, 1).Value = "Nr";
        blatt.Cell(Kopfzeile, 2).Value = "Zu- und Vorname";
        blatt.Row(Kopfzeile).Style.Font.Bold = true;

        // Eine Zeile pro Person
        var zeile = Kopfzeile + 1;
        foreach (var schueler in liste.Schueler)
        {
            blatt.Cell(zeile, 1).Value = schueler.Nr;
            blatt.Cell(zeile, 2).Value = schueler.ZuUndVorname;
            zeile++;
        }

        blatt.Columns().AdjustToContents();
        mappe.SaveAs(ziel);
    }

    public static void Schreiben(Klassenliste liste, string datei)
    {
        using var stream = File.Create(datei);
        Schreiben(liste, stream);
    }
}

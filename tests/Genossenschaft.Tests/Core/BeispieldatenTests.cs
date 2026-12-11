using ClosedXML.Excel;
using Genossenschaft.Core.Beispieldaten;

namespace Genossenschaft.Tests.Core;

public class BeispieldatenTests
{
    [Fact]
    public void Klasse_hat_gewuenschte_Anzahl_ohne_doppelte_Namen_und_durchgehende_Nummern()
    {
        var liste = new Beispieldatengenerator().ErzeugeKlasse("1IT26", "2026/27", 28);

        Assert.Equal(28, liste.Schueler.Count);
        Assert.Equal(28, liste.Schueler.Select(s => (s.Nachname, s.Vorname)).Distinct().Count());
        Assert.Equal(Enumerable.Range(1, 28), liste.Schueler.Select(s => s.Nr));
    }

    [Fact]
    public void Gleicher_Startwert_ergibt_dieselben_Personen()
    {
        var erste = new Beispieldatengenerator(42).ErzeugeKlasse("1IT26", "2026/27", 20);
        var zweite = new Beispieldatengenerator(42).ErzeugeKlasse("1IT26", "2026/27", 20);

        Assert.Equal(erste.Schueler, zweite.Schueler);
    }

    [Theory]
    [InlineData(false, "Huber Anna")]
    [InlineData(true, "Huber Anna - R")]
    public void Zu_und_Vorname_wie_in_der_Klassenliste(bool repetent, string erwartet)
    {
        Assert.Equal(erwartet, new Schueler(1, "Huber", "Anna", repetent).ZuUndVorname);
    }

    [Fact]
    public void Naechstes_Schuljahr_laesst_eine_Person_weg_und_nummeriert_neu()
    {
        var vorher = new Beispieldatengenerator().ErzeugeKlasse("1IT26", "2026/27", 10);

        var nachher = Beispieldatengenerator.NaechstesSchuljahr(vorher, "2IT26", "2027/28", fehlendeNr: 3);

        Assert.Equal(9, nachher.Schueler.Count);
        Assert.DoesNotContain(nachher.Schueler, s => s.Nachname == vorher.Schueler[2].Nachname && s.Vorname == vorher.Schueler[2].Vorname);
        Assert.Equal(Enumerable.Range(1, 9), nachher.Schueler.Select(s => s.Nr));
    }

    [Fact]
    public void Excel_Datei_hat_den_Aufbau_aus_F01()
    {
        var liste = new Klassenliste("1IT26", "2026/27",
        [
            new Schueler(1, "Auer", "Anna", false),
            new Schueler(2, "Berger", "Paul", true),
        ]);

        using var stream = new MemoryStream();
        KlassenlisteExcel.Schreiben(liste, stream);

        // Datei wieder öffnen und Zelle für Zelle prüfen.
        stream.Position = 0;
        using var mappe = new XLWorkbook(stream);
        var blatt = mappe.Worksheet(1);

        Assert.Equal("1IT26", blatt.Cell(1, 1).GetString());
        Assert.Equal("2026/27", blatt.Cell(1, 2).GetString());
        Assert.Equal(2, blatt.Cell(1, 3).GetValue<int>());
        Assert.Equal("Nr", blatt.Cell(3, 1).GetString());
        Assert.Equal("Zu- und Vorname", blatt.Cell(3, 2).GetString());
        Assert.Equal(1, blatt.Cell(4, 1).GetValue<int>());
        Assert.Equal("Auer Anna", blatt.Cell(4, 2).GetString());
        Assert.Equal("Berger Paul - R", blatt.Cell(5, 2).GetString());
    }
}

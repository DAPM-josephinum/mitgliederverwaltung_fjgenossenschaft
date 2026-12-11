using Genossenschaft.Core.Modelle;
using Genossenschaft.Data;
using Microsoft.Data.Sqlite;
using Microsoft.EntityFrameworkCore;

namespace Genossenschaft.Tests.Data;

/// <summary>
/// Prüft Migrationen und Startwerte mit einer SQLite-Datenbank im Arbeitsspeicher.
/// </summary>
public class DatenbankTests : IDisposable
{
    // Eine In-Memory-Datenbank lebt nur so lange, wie die Verbindung offen ist.
    private readonly SqliteConnection verbindung = new("Data Source=:memory:");

    public DatenbankTests() => verbindung.Open();

    public void Dispose() => verbindung.Dispose();

    private GenossenschaftDbContext NeuerKontext() =>
        new(new DbContextOptionsBuilder<GenossenschaftDbContext>().UseSqlite(verbindung).Options);

    [Fact]
    public void Migrationen_legen_Einstellungen_mit_Startwerten_an()
    {
        using var db = NeuerKontext();

        db.Database.Migrate();

        var betrag = db.Einstellungen.Single(e => e.Schluessel == Einstellung.BetragProAnteil);
        Assert.Equal("10.00", betrag.Wert);
        Assert.True(db.Einstellungen.Any(e => e.Schluessel == Einstellung.NameDerGenossenschaft));
    }

    [Fact]
    public void Jede_Aenderung_am_Modell_hat_eine_Migration()
    {
        // Schlägt fehl, wenn jemand eine Tabelle ändert und „dotnet ef migrations add“ vergisst.
        using var db = NeuerKontext();

        Assert.False(db.Database.HasPendingModelChanges(),
            "Modell und Migrationen passen nicht zusammen. Neue Migration anlegen (siehe README).");
    }
}

public class DatenbankpfadTests
{
    [Fact]
    public void Relativer_Pfad_wird_an_den_Anwendungsordner_angehaengt_und_Ordner_angelegt()
    {
        var anwendungsordner = Path.Combine(Path.GetTempPath(), "Genossenschaft.Tests", Guid.NewGuid().ToString());
        try
        {
            var ergebnis = Datenbankpfad.MitVollstaendigemPfad("Data Source=Daten/test.db", anwendungsordner);

            var erwartet = Path.Combine(anwendungsordner, "Daten", "test.db");
            Assert.Equal(erwartet, new SqliteConnectionStringBuilder(ergebnis).DataSource);
            Assert.True(Directory.Exists(Path.Combine(anwendungsordner, "Daten")));
        }
        finally
        {
            Directory.Delete(anwendungsordner, recursive: true);
        }
    }

    [Fact]
    public void Datenbank_im_Arbeitsspeicher_bleibt_unveraendert()
    {
        Assert.Equal("Data Source=:memory:", Datenbankpfad.MitVollstaendigemPfad("Data Source=:memory:", "C:/egal"));
    }
}

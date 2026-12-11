using Genossenschaft.Core.Modelle;
using Microsoft.EntityFrameworkCore;

namespace Genossenschaft.Data;

/// <summary>
/// Zugang zur Datenbank (SQLite). Jede DbSet-Eigenschaft ist eine Tabelle.
/// Ändert sich hier etwas, braucht es eine neue Migration (siehe README, Abschnitt Datenbank).
/// </summary>
public class GenossenschaftDbContext(DbContextOptions<GenossenschaftDbContext> options) : DbContext(options)
{
    /// <summary>Tabelle „Einstellungen“: Schlüssel und Wert.</summary>
    public DbSet<Einstellung> Einstellungen => Set<Einstellung>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        modelBuilder.Entity<Einstellung>(tabelle =>
        {
            tabelle.HasKey(e => e.Schluessel);
            tabelle.Property(e => e.Schluessel).HasMaxLength(100);
            tabelle.Property(e => e.Wert).HasMaxLength(1000);

            // Startwerte, die mit der ersten Migration in die Datenbank kommen.
            tabelle.HasData(
                new Einstellung { Schluessel = Einstellung.NameDerGenossenschaft, Wert = "FJ Genossenschaft" },
                new Einstellung { Schluessel = Einstellung.BetragProAnteil, Wert = "10.00" });
        });
    }
}

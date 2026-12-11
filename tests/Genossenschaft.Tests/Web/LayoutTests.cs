using System.Reflection;
using Bunit;
using Genossenschaft.Web.Components.Layout;
using Genossenschaft.Web.Components.Shared;
using Microsoft.AspNetCore.Components;

namespace Genossenschaft.Tests.Web;

/// <summary>
/// Prüft das Grundlayout: Seitenleiste auf Deutsch und zu jedem Eintrag gibt es eine Seite.
/// </summary>
public class LayoutTests : BunitContext
{
    [Fact]
    public void Seitenleiste_zeigt_alle_Seiten_aus_dem_Plan()
    {
        var menue = Render<NavMenu>();

        var eintraege = menue.FindAll("a.nav-link").Select(a => a.TextContent.Trim()).ToList();

        Assert.Equal(
        [
            "Übersicht",
            "Personenliste",
            "Klassenliste importieren",
            "Ausgetretene",
            "Revision",
            "Nachrichten und Termine",
            "Geschenkkörbe und Bestellungen",
            "Zugänge und Einstellungen",
            "MCP-Zugänge",
            "Generalversammlung",
        ], eintraege);
    }

    [Fact]
    public void Jeder_Eintrag_der_Seitenleiste_fuehrt_zu_einer_vorhandenen_Seite()
    {
        // Alle Adressen, die eine Seite mit @page "/..." in der Web-Anwendung anbietet.
        var seiten = typeof(NavMenu).Assembly.GetTypes()
            .SelectMany(t => t.GetCustomAttributes<RouteAttribute>())
            .Select(r => r.Template.TrimStart('/'))
            .ToHashSet();

        var menue = Render<NavMenu>();
        var links = menue.FindAll("a.nav-link").Select(a => a.GetAttribute("href") ?? "");

        Assert.All(links, link => Assert.Contains(link, seiten));
    }

    [Fact]
    public void Platzhalter_nennt_das_Arbeitspaket()
    {
        var seite = Render<Platzhalter>(p => p
            .Add(x => x.Titel, "Revision")
            .Add(x => x.Arbeitspaket, "AP-06"));

        Assert.Equal("Revision", seite.Find("h1").TextContent);
        Assert.Contains("Folgt in AP-06.", seite.Find(".alert").TextContent);
    }
}

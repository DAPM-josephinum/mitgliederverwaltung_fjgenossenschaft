using Genossenschaft.Data;
using Genossenschaft.Web.Components;
using Microsoft.EntityFrameworkCore;

var builder = WebApplication.CreateBuilder(args);

// Geheimnisse (Mail-Passwort, Push-Schlüssel) stehen nie im Code und nie auf GitHub (N-06).
// Sie kommen in die Datei appsettings.Local.json neben dieser Datei. Die Datei ist in der
// .gitignore gesperrt; als Vorlage dient appsettings.Local.Beispiel.json.
// Sie wird zuletzt geladen und überschreibt deshalb Werte aus appsettings.json.
builder.Configuration.AddJsonFile("appsettings.Local.json", optional: true, reloadOnChange: true);

// Datenbank: SQLite-Datei, Pfad steht in appsettings.json unter ConnectionStrings:Genossenschaft.
// Ein relativer Pfad bezieht sich auf den Ordner der Anwendung.
var verbindung = Datenbankpfad.MitVollstaendigemPfad(
    builder.Configuration.GetConnectionString("Genossenschaft")
        ?? throw new InvalidOperationException("ConnectionStrings:Genossenschaft fehlt in appsettings.json."),
    builder.Environment.ContentRootPath);

// Die Factory erzeugt pro Vorgang einen eigenen DbContext. Das ist bei Blazor Server wichtig,
// weil eine interaktive Seite lange offen bleibt und ein DbContext nicht lange leben soll.
builder.Services.AddDbContextFactory<GenossenschaftDbContext>(options => options.UseSqlite(verbindung));

// Blazor: Seiten werden am Server erzeugt, interaktive Teile laufen über eine Verbindung zum Server.
builder.Services.AddRazorComponents()
    .AddInteractiveServerComponents();

var app = builder.Build();

// Beim Start alle noch fehlenden Migrationen anwenden. Gibt es die Datei noch nicht, wird sie angelegt.
using (var scope = app.Services.CreateScope())
{
    var db = scope.ServiceProvider.GetRequiredService<GenossenschaftDbContext>();
    db.Database.Migrate();
}

if (!app.Environment.IsDevelopment())
{
    // Im Betrieb: freundliche Fehlerseite statt technischer Details, und nur HTTPS (HSTS).
    app.UseExceptionHandler("/Error", createScopeForErrors: true);
    app.UseHsts();
}
app.UseStatusCodePagesWithReExecute("/not-found", createScopeForStatusCodePages: true);
app.UseHttpsRedirection();

app.UseAntiforgery();

app.MapStaticAssets();
app.MapRazorComponents<App>()
    .AddInteractiveServerRenderMode();

app.Run();

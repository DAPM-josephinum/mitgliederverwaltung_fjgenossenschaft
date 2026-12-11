using Genossenschaft.Web.Components;

var builder = WebApplication.CreateBuilder(args);

// Geheimnisse (Mail-Passwort, Push-Schlüssel) stehen nie im Code und nie auf GitHub (N-06).
// Sie kommen in die Datei appsettings.Local.json neben dieser Datei. Die Datei ist in der
// .gitignore gesperrt; als Vorlage dient appsettings.Local.Beispiel.json.
// Sie wird zuletzt geladen und überschreibt deshalb Werte aus appsettings.json.
builder.Configuration.AddJsonFile("appsettings.Local.json", optional: true, reloadOnChange: true);

// Blazor: Seiten werden am Server erzeugt, interaktive Teile laufen über eine Verbindung zum Server.
builder.Services.AddRazorComponents()
    .AddInteractiveServerComponents();

var app = builder.Build();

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

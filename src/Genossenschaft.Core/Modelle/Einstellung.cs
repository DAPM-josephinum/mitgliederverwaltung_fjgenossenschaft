namespace Genossenschaft.Core.Modelle;

/// <summary>
/// Eine Einstellung der Anwendung als Paar aus Schlüssel und Wert (Projektplan Kapitel 6),
/// z. B. Schlüssel „BetragProAnteil“, Wert „10.00“.
/// So lassen sich Werte ändern, ohne den Code anzupassen.
/// </summary>
public class Einstellung
{
    /// <summary>Schlüssel für den Namen der Genossenschaft.</summary>
    public const string NameDerGenossenschaft = "NameDerGenossenschaft";

    /// <summary>Schlüssel für den Betrag eines Geschäftsanteils in Euro (F-09).</summary>
    public const string BetragProAnteil = "BetragProAnteil";

    /// <summary>Eindeutiger Name der Einstellung, zugleich Primärschlüssel der Tabelle.</summary>
    public string Schluessel { get; set; } = "";

    /// <summary>Wert als Text. Zahlen mit Punkt als Dezimaltrennzeichen, z. B. „10.00“.</summary>
    public string Wert { get; set; } = "";
}

using Microsoft.EntityFrameworkCore.Migrations;

#nullable disable

#pragma warning disable CA1814 // Prefer jagged arrays over multidimensional

namespace Genossenschaft.Data.Migrationen
{
    /// <inheritdoc />
    public partial class Start : Migration
    {
        /// <inheritdoc />
        protected override void Up(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.CreateTable(
                name: "Einstellungen",
                columns: table => new
                {
                    Schluessel = table.Column<string>(type: "TEXT", maxLength: 100, nullable: false),
                    Wert = table.Column<string>(type: "TEXT", maxLength: 1000, nullable: false)
                },
                constraints: table =>
                {
                    table.PrimaryKey("PK_Einstellungen", x => x.Schluessel);
                });

            migrationBuilder.InsertData(
                table: "Einstellungen",
                columns: new[] { "Schluessel", "Wert" },
                values: new object[,]
                {
                    { "BetragProAnteil", "10.00" },
                    { "NameDerGenossenschaft", "FJ Genossenschaft" }
                });
        }

        /// <inheritdoc />
        protected override void Down(MigrationBuilder migrationBuilder)
        {
            migrationBuilder.DropTable(
                name: "Einstellungen");
        }
    }
}

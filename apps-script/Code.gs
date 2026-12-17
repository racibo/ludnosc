/**
 * Prywatny pośrednik Google Sheets dla ludnosc.racibo.pl.
 *
 * Wklej ten plik do projektu Google Apps Script powiązanego z Twoim kontem.
 * Uzupełnij dwa identyfikatory arkuszy oraz ustaw SHEETS_PROXY_TOKEN
 * w ustawieniach projektu (Project Settings -> Script properties).
 *
 * Nie umieszczaj prawdziwych identyfikatorów ani tokenu w publicznym repozytorium.
 */

const CONFIG = {
  mainSpreadsheetId: "WSTAW_ID_GLOWNEGO_ARKUSZA",
  coordinatesSpreadsheetId: "WSTAW_ID_ARKUSZA_WSPOLRZEDNYCH",
  tokenProperty: "SHEETS_PROXY_TOKEN"
};

const ALLOWED_SHEETS = new Set([
  "Liczby do aktualizacji",
  "Aglomeracja Warszawy",
  "panstwamiasta"
]);

function doGet(e) {
  const expectedToken = PropertiesService.getScriptProperties()
    .getProperty(CONFIG.tokenProperty);
  const suppliedToken = String((e && e.parameter && e.parameter.token) || "");

  if (!expectedToken || !safeEquals_(expectedToken, suppliedToken)) {
    return ContentService.createTextOutput("ERROR: unauthorized")
      .setMimeType(ContentService.MimeType.TEXT);
  }

  const sheetName = String((e && e.parameter && e.parameter.sheet) || "Liczby do aktualizacji");
  if (!ALLOWED_SHEETS.has(sheetName)) {
    return ContentService.createTextOutput("ERROR: unknown sheet")
      .setMimeType(ContentService.MimeType.TEXT);
  }

  try {
    const spreadsheetId = sheetName === "panstwamiasta"
      ? CONFIG.coordinatesSpreadsheetId
      : CONFIG.mainSpreadsheetId;

    if (!spreadsheetId || spreadsheetId.startsWith("WSTAW_ID_")) {
      throw new Error("Uzupełnij identyfikatory arkuszy w CONFIG.");
    }

    const spreadsheet = SpreadsheetApp.openById(spreadsheetId);
    const sheet = spreadsheet.getSheetByName(sheetName);
    if (!sheet) throw new Error("Nie znaleziono zakładki: " + sheetName);

    const lastRow = sheet.getLastRow();
    const lastColumn = sheet.getLastColumn();
    if (!lastRow || !lastColumn) {
      return ContentService.createTextOutput("")
        .setMimeType(ContentService.MimeType.CSV);
    }

    const values = sheet.getRange(1, 1, lastRow, lastColumn).getDisplayValues();
    const csv = values.map(row => row.map(csvCell_).join(",")).join("\r\n");

    return ContentService.createTextOutput(csv)
      .setMimeType(ContentService.MimeType.CSV);
  } catch (error) {
    return ContentService.createTextOutput("ERROR: " + String(error.message || error))
      .setMimeType(ContentService.MimeType.TEXT);
  }
}

function csvCell_(value) {
  const text = String(value == null ? "" : value);
  return '"' + text.replace(/"/g, '""') + '"';
}

function safeEquals_(a, b) {
  if (a.length !== b.length) return false;
  let difference = 0;
  for (let i = 0; i < a.length; i++) {
    difference |= a.charCodeAt(i) ^ b.charCodeAt(i);
  }
  return difference === 0;
}

const SHEET_ID = "1ODLdLJTUXReay6xfE_UTGO9XoP-iijXwMGa7tqtnm_E";
const CITY_COORDINATES_SHEET_ID = "1TmRHJDv6IMlGwg761JV50M8vS4zXTdWBtjDziAleSQI";
const ALLOWED_SHEETS = new Set(["Liczby do aktualizacji", "Aglomeracja Warszawy", "panstwamiasta"]);

exports.handler = async (event) => {
  const sheet = event.queryStringParameters?.sheet || "Liczby do aktualizacji";
  if (!ALLOWED_SHEETS.has(sheet)) {
    return { statusCode: 400, headers: { "content-type": "application/json" }, body: JSON.stringify({ error: "Nieznana zakładka arkusza." }) };
  }

  const sourceId = sheet === "panstwamiasta" ? CITY_COORDINATES_SHEET_ID : SHEET_ID;
  const url = new URL(`https://docs.google.com/spreadsheets/d/${sourceId}/gviz/tq`);
  url.searchParams.set("tqx", "out:csv");
  url.searchParams.set("sheet", sheet);

  try {
    const response = await fetch(url, {
      headers: { "user-agent": "LudnoscAtlas/1.0" },
      signal: AbortSignal.timeout(15000)
    });
    if (!response.ok) {
      return { statusCode: 502, headers: { "content-type": "application/json" }, body: JSON.stringify({ error: `Google Sheets zwrócił HTTP ${response.status}.` }) };
    }
    const body = await response.text();
    if (!body || body.trim().startsWith("<!DOCTYPE") || body.includes("google.visualization.Query.setResponse")) {
      return { statusCode: 502, headers: { "content-type": "application/json" }, body: JSON.stringify({ error: "Źródło nie zwróciło pliku CSV. Sprawdź dostępność arkusza." }) };
    }
    return {
      statusCode: 200,
      headers: {
        "content-type": "text/csv; charset=utf-8",
        "cache-control": "public, max-age=300, s-maxage=300",
        "access-control-allow-origin": "*"
      },
      body
    };
  } catch (error) {
    return {
      statusCode: 504,
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ error: "Nie udało się połączyć z Google Sheets.", detail: error.message })
    };
  }
};

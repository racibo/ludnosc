const ALLOWED_SHEETS = new Set([
  "Liczby do aktualizacji",
  "Aglomeracja Warszawy",
  "panstwamiasta"
]);

exports.handler = async (event) => {
  const sheet = event.queryStringParameters?.sheet || "Liczby do aktualizacji";
  if (!ALLOWED_SHEETS.has(sheet)) {
    return {
      statusCode: 400,
      headers: { "content-type": "application/json; charset=utf-8" },
      body: JSON.stringify({ error: "Nieznana zakładka arkusza." })
    };
  }

  const proxyUrl = process.env.GOOGLE_SHEETS_PROXY_URL;
  const proxyToken = process.env.GOOGLE_SHEETS_PROXY_TOKEN;

  if (!proxyUrl || !proxyToken) {
    return {
      statusCode: 503,
      headers: { "content-type": "application/json; charset=utf-8" },
      body: JSON.stringify({ error: "Źródło danych nie jest jeszcze skonfigurowane." })
    };
  }

  try {
    const url = new URL(proxyUrl);
    if (url.protocol !== "https:" || url.hostname !== "script.google.com") {
      throw new Error("Nieprawidłowy adres Apps Script.");
    }
    url.searchParams.set("sheet", sheet);
    url.searchParams.set("token", proxyToken);

    const response = await fetch(url, {
      headers: { "user-agent": "LudnoscAtlas/1.0" },
      signal: AbortSignal.timeout(15000),
      redirect: "follow"
    });

    if (!response.ok) {
      return {
        statusCode: 502,
        headers: { "content-type": "application/json; charset=utf-8" },
        body: JSON.stringify({ error: "Prywatne źródło danych zwróciło błąd HTTP " + response.status + "." })
      };
    }

    const body = await response.text();
    if (
      !body ||
      body.startsWith("ERROR:") ||
      body.trim().startsWith("<!DOCTYPE") ||
      body.includes("google.visualization.Query.setResponse")
    ) {
      return {
        statusCode: 502,
        headers: { "content-type": "application/json; charset=utf-8" },
        body: JSON.stringify({
          error: body.startsWith("ERROR:")
            ? "Prywatne źródło danych odrzuciło zapytanie. Sprawdź konfigurację Apps Script."
            : "Źródło nie zwróciło prawidłowego pliku CSV."
        })
      };
    }

    return {
      statusCode: 200,
      headers: {
        "content-type": "text/csv; charset=utf-8",
        "cache-control": "public, max-age=300, s-maxage=300",
        "x-content-type-options": "nosniff"
      },
      body
    };
  } catch (error) {
    return {
      statusCode: 504,
      headers: { "content-type": "application/json; charset=utf-8" },
      body: JSON.stringify({
        error: "Nie udało się połączyć z prywatnym źródłem danych."
      })
    };
  }
};

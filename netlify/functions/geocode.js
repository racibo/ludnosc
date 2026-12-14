exports.handler = async (event) => {
  const city = String(event.queryStringParameters?.city || "").trim();
  if (!city || city.length > 120) {
    return { statusCode: 400, headers: { "content-type": "application/json" }, body: JSON.stringify({ error: "Podaj prawidłową nazwę miasta." }) };
  }

  const url = new URL("https://nominatim.openstreetmap.org/search");
  url.searchParams.set("format", "jsonv2");
  url.searchParams.set("city", city);
  url.searchParams.set("country", "Poland");
  url.searchParams.set("countrycodes", "pl");
  url.searchParams.set("limit", "1");
  url.searchParams.set("addressdetails", "0");

  try {
    const response = await fetch(url, {
      headers: {
        "user-agent": "LudnoscAtlas/1.0 (city coordinate lookup)",
        "accept-language": "pl"
      },
      signal: AbortSignal.timeout(12000)
    });
    if (!response.ok) {
      return { statusCode: 502, headers: { "content-type": "application/json" }, body: JSON.stringify({ error: "Usługa geokodowania jest chwilowo niedostępna." }) };
    }
    const results = await response.json();
    if (!results.length) {
      return { statusCode: 404, headers: { "content-type": "application/json" }, body: JSON.stringify({ error: "Nie znaleziono miasta." }) };
    }
    return {
      statusCode: 200,
      headers: {
        "content-type": "application/json; charset=utf-8",
        "cache-control": "public, max-age=2592000, s-maxage=2592000",
        "access-control-allow-origin": "*"
      },
      body: JSON.stringify({ lat: Number(results[0].lat), lon: Number(results[0].lon) })
    };
  } catch (error) {
    return { statusCode: 504, headers: { "content-type": "application/json" }, body: JSON.stringify({ error: "Nie udało się ustalić współrzędnych miasta." }) };
  }
};

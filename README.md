# Ludność miast Polski

Interaktywny atlas historycznych danych demograficznych. Projekt działa jako aplikacja HTML/CSS/JavaScript, z wykresami Plotly.js, mapą Leaflet i funkcją Netlify pośredniczącą w pobieraniu danych z Google Sheets.

## Funkcje

- porównywanie historycznej liczby mieszkańców wybranych miast;
- gotowe grupy: Trójmiasto, Małe Trójmiasto, GOP, Aglomeracja Łódzka i Aglomeracja Warszawy;
- opcjonalne uwzględnianie miast zagranicznych oznaczonych w źródle;
- wykres zmian liczby mieszkańców i analiza pozycji w rankingu;
- ranking z wyborem najbliższego dostępnego pomiaru i tolerancji lat;
- eksport porównania do CSV;
- mapa wybranych miast z proporcjonalnymi punktami;
- ręczne odświeżanie danych.

## Wdrożenie na Netlify

1. W Netlify wybierz **Add new site → Import an existing project**.
2. Połącz GitHub i wybierz repozytorium `racibo/ludnosc`.
3. Netlify odczyta konfigurację z `netlify.toml`. Katalog publikacji to `.`, a funkcje znajdują się w `netlify/functions`.
4. Po wdrożeniu dodaj `ludnosc.racibo.pl` w **Domain management**.
5. Skonfiguruj rekord DNS zgodnie z wartością wskazaną przez Netlify.

Nie jest potrzebne konto Render, serwer Pythona ani osobny hosting. Każdy commit do głównej gałęzi może automatycznie uruchamiać nowe wdrożenie.

## Uruchomienie lokalne

Wymagany Node.js 18 lub nowszy oraz Netlify CLI:

```bash
npm install -g netlify-cli
netlify dev
```

Otwórz adres lokalny podany przez Netlify CLI. Proxy do arkusza działa wtedy tak samo jak na produkcji, o ile zmienne środowiskowe są skonfigurowane lokalnie.

## Źródło danych

Aplikacja pobiera dane przez `/.netlify/functions/sheets`. Funkcja dopuszcza wyłącznie trzy zakładki: `Liczby do aktualizacji`, `Aglomeracja Warszawy` i `panstwamiasta`.

W konfiguracji prywatnego źródła funkcja pobiera CSV z Google Apps Script działającego z uprawnieniami właściciela arkuszy. Adres web app i token są przechowywane jako zmienne środowiskowe Netlify (`GOOGLE_SHEETS_PROXY_URL`, `GOOGLE_SHEETS_PROXY_TOKEN`), a nie w kodzie frontendu. Instrukcja konfiguracji znajduje się w [docs/PRIVATE-SHEETS-SETUP.md](docs/PRIVATE-SHEETS-SETUP.md).

Uwaga: funkcja Netlify nadal udostępnia atlasowi dane potrzebne do działania. To rozwiązanie ukrywa bezpośredni dostęp do oryginalnych arkuszy, ale nie uniemożliwia technicznie pobrania danych z publicznej aplikacji.

## Interpretacja danych

Oznaczenia przybliżonych lat (`ok.`, `około`, `~`) są zachowywane w etykietach. Daty zapisane jako wieki rzymskie są zamieniane na umowny rok środkowy lub przybliżenie początku, połowy albo końca wieku. Liczby mieszkańców są odczytywane jako liczby całkowite z usunięciem separatorów tysięcy i przypisów.

W rankingu wybierany jest pomiar najbliższy rokowi odniesienia; przy takim samym dystansie preferowany jest nowszy pomiar.

## Mapa

Mapa wykorzystuje Leaflet i OpenStreetMap. Współrzędne są przechowywane lokalnie w `app.js`, bez geokodowania podczas otwierania strony. Obecna tabela lokalizacji obejmuje część miast; miasta bez przypisanych współrzędnych są jawnie wymieniane pod mapą. Tabelę można stopniowo uzupełniać.

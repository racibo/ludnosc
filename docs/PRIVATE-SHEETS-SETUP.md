# Prywatne źródło danych Google Sheets

Ta konfiguracja odcina publiczny dostęp do oryginalnych arkuszy. Frontend nadal pobiera dane przez dotychczasowy adres Netlify Function, więc nie wymaga zmian w `app.js`.

## Ważne

- Nie zmieniaj uprawnień arkuszy na prywatne, dopóki nowy mechanizm nie przejdzie testów.
- Nie wpisuj prawdziwych identyfikatorów arkuszy ani tokenu do publicznego repozytorium.
- Publiczny endpoint Netlify nadal udostępnia dane używane przez atlas. To ukrywa oryginalne arkusze i utrudnia przypadkowy dostęp, ale nie jest ochroną przed osobą, która potrafi pobierać dane z publicznej aplikacji.

## 1. Utwórz Apps Script

1. Zaloguj się na konto Google, które ma dostęp do obu arkuszy.
2. Otwórz https://script.google.com/ i utwórz nowy projekt.
3. Zastąp zawartość pliku `Code.gs` kodem z pliku `apps-script/Code.gs` w tym repozytorium.
4. W kodzie uzupełnij:
   - `mainSpreadsheetId` — identyfikator głównego arkusza, zawierającego zakładki `Liczby do aktualizacji` i `Aglomeracja Warszawy`;
   - `coordinatesSpreadsheetId` — identyfikator arkusza zawierającego zakładkę `panstwamiasta`.
   
   Identyfikator to fragment adresu Google Sheets pomiędzy `/d/` a kolejnym ukośnikiem.
5. W ustawieniach projektu (Project Settings) znajdź **Script properties** i dodaj:
   - Property: `SHEETS_PROXY_TOKEN`
   - Value: długi, losowy sekret (co najmniej 32 znaki). Zachowaj go do konfiguracji Netlify.
6. Zapisz projekt.

## 2. Wdróż Apps Script jako web app

1. Kliknij **Deploy → New deployment**.
2. Wybierz typ **Web app**.
3. Ustaw **Execute as: Me**.
4. Ustaw dostęp: **Anyone** (każdy, także niezalogowany).
5. Kliknij **Deploy** i zaakceptuj wymagane uprawnienia.
6. Skopiuj adres web app kończący się na `/exec`.

Dostęp anonimowy jest potrzebny, aby Netlify mogło wywołać skrypt bez logowania. Sam skrypt nie zwraca danych bez poprawnego tokenu.

## 3. Dodaj zmienne w Netlify

W ustawieniach witryny Netlify otwórz **Environment variables** i dodaj:

| Nazwa | Wartość |
|---|---|
| `GOOGLE_SHEETS_PROXY_URL` | adres Apps Script kończący się na `/exec` |
| `GOOGLE_SHEETS_PROXY_TOKEN` | dokładnie ten sam sekret co w Script properties |

Ustaw je dla kontekstu produkcyjnego. Nie dodawaj tych wartości do plików repozytorium ani do kodu strony.

## 4. Test przed zmianą prywatności arkuszy

Po wdrożeniu zmiany Netlify sprawdź kolejno te adresy w przeglądarce:

- `https://ludnosc.racibo.pl/.netlify/functions/sheets?sheet=Liczby%20do%20aktualizacji`
- `https://ludnosc.racibo.pl/.netlify/functions/sheets?sheet=Aglomeracja%20Warszawy`
- `https://ludnosc.racibo.pl/.netlify/functions/sheets?sheet=panstwamiasta`

Każdy powinien zwrócić CSV, a nie komunikat błędu. Następnie sprawdź atlas: wykres główny, ranking, porównania, mapę i ręczne odświeżanie.

Dodatkowo otwórz adres Apps Script w nowej karcie bez parametru tokenu. Nie może zwrócić danych arkusza.

## 5. Dopiero po pozytywnych testach

Zmień udostępnianie obu oryginalnych arkuszy na ograniczone do właściciela i osób, które rzeczywiście muszą je edytować. Ponownie przetestuj wszystkie trzy zakładki i cały atlas.

## Aktualizacja skryptu

Jeżeli później zmienisz kod Apps Script, użyj **Deploy → Manage deployments → Edit** i utwórz nową wersję istniejącego wdrożenia. Samo zapisanie pliku `Code.gs` nie aktualizuje opublikowanej wersji web app.

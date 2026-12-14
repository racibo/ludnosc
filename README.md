# Ludność miast Polski

Interaktywny atlas danych historycznych o ludności miast. Aplikacja jest zbudowana w Pythonie, Streamlit, Pandas i Plotly.

## Funkcje

- porównywanie historycznej liczby mieszkańców wybranych miast;
- gotowe grupy: Trójmiasto, Małe Trójmiasto, GOP, Aglomeracja Łódzka i Aglomeracja Warszawy;
- opcjonalne uwzględnianie miast zagranicznych oznaczonych w źródle;
- analiza zmian pozycji miast w rankingu;
- ranking z wyborem najbliższego dostępnego pomiaru i tolerancji lat;
- eksport danych z porównania do CSV;
- pamięć podręczna danych przez godzinę oraz ręczne odświeżenie.

## Uruchomienie lokalne

Wymagany Python 3.10 lub nowszy.

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS / Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Aplikacja pobiera dane bezpośrednio z publicznego arkusza Google Sheets. Identyfikator arkusza i nazwy zakładek są ustawione w `app.py`. Nie są wymagane klucze API.

## Wdrożenie

### Streamlit Community Cloud

1. Zaloguj się do Streamlit Community Cloud.
2. Wybierz repozytorium `racibo/ludnosc`, gałąź `main` i plik `app.py`.
3. Wdróż aplikację. Platforma nada jej adres w domenie `*.streamlit.app`.

### Własna domena `ludnosc.racibo.pl`

Streamlit Community Cloud nie zapewnia bezpośredniego przypisania własnej domeny. Aby użyć `ludnosc.racibo.pl`, aplikację należy uruchomić na hostingu obsługującym długotrwały proces Pythona i własne domeny (np. Railway, Render lub VPS), a następnie skonfigurować rekord DNS oraz HTTPS zgodnie z instrukcją wybranego hostingu. Sam rekord DNS nie wystarczy, jeśli usługa hostingowa nie jest skonfigurowana do obsługi tej domeny.

## Źródło i interpretacja danych

Dane pochodzą z arkusza Google Sheets. Aplikacja zachowuje oznaczenia przybliżonych dat (`~`) i odróżnia miasta zagraniczne na podstawie znaczników zapisanych przy nazwie. W rankingach, jeśli nie ma pomiaru dokładnie z wybranego roku, można dopuścić pomiar z sąsiednich lat. Najpierw wybierany jest pomiar najbliższy, a przy remisie — nowszy.

Wartości w arkuszu są interpretowane jako całkowita liczba mieszkańców. Przed wdrożeniem produkcyjnym warto zweryfikować nietypowe zapisy liczbowe w arkuszu źródłowym.

## Rozwój

Kolejny etap może dodać mapę miast. Do wiarygodnej mapy potrzebna jest osobna, kontrolowana tabela współrzędnych (lub granic administracyjnych), dopasowana do nazw miast w źródle. Aplikacja nie wykonuje geokodowania wszystkich miast przy każdym uruchomieniu, żeby uniknąć limitów zewnętrznych usług i niestabilnego czasu ładowania.

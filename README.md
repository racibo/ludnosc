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

## Wdrożenie na Render

W repozytorium znajduje się `render.yaml` oraz `Dockerfile`, więc konfiguracja usługi jest opisana jako Blueprint.

1. Zaloguj się do [Render](https://render.com/) i połącz konto GitHub.
2. Wybierz **New → Blueprint** i wskaż repozytorium `racibo/ludnosc`.
3. Render odczyta `render.yaml` i utworzy usługę `ludnosc`.
4. Po pierwszym wdrożeniu otwórz ustawienia usługi → **Custom Domains** i dodaj `ludnosc.racibo.pl`.
5. Render pokaże wymagany rekord DNS. Dodaj dokładnie wskazany rekord w panelu autorytatywnego DNS domeny, a potem poczekaj na weryfikację i certyfikat HTTPS.

Blueprint używa bezpłatnego planu Render. Darmowa usługa może usypiać się po okresie bezczynności; pierwsze otwarcie po uśpieniu może więc potrwać dłużej. Jeśli zależy Ci na stałej gotowości, zmień plan na płatny w ustawieniach usługi.

## Alternatywa: Streamlit Community Cloud

Możesz również wdrożyć aplikację bezpośrednio z GitHuba w Streamlit Community Cloud, wybierając repozytorium `racibo/ludnosc`, gałąź `main` i plik `app.py`. Otrzymasz wtedy adres w domenie `*.streamlit.app`. Ta platforma nie przypisuje bezpośrednio własnej domeny `ludnosc.racibo.pl`.

## Źródło i interpretacja danych

Dane pochodzą z arkusza Google Sheets. Aplikacja zachowuje oznaczenia przybliżonych dat (`~`) i odróżnia miasta zagraniczne na podstawie znaczników zapisanych przy nazwie. W rankingach, jeśli nie ma pomiaru dokładnie z wybranego roku, można dopuścić pomiar z sąsiednich lat. Najpierw wybierany jest pomiar najbliższy, a przy remisie — nowszy.

Wartości w arkuszu są interpretowane jako całkowita liczba mieszkańców. Przed wdrożeniem produkcyjnym warto zweryfikować nietypowe zapisy liczbowe w arkuszu źródłowym.

## Rozwój

Kolejny etap może dodać mapę miast. Do wiarygodnej mapy potrzebna jest osobna, kontrolowana tabela współrzędnych (lub granic administracyjnych), dopasowana do nazw miast w źródle. Aplikacja nie wykonuje geokodowania wszystkich miast przy każdym uruchomieniu, żeby uniknąć limitów zewnętrznych usług i niestabilnego czasu ładowania.

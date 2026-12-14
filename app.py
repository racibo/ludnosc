import re
import urllib.parse
from typing import Optional

import pandas as pd
import plotly.express as px
import streamlit as st

# ---------------------------------------------------------------------------
# Konfiguracja
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="Ludność miast Polski",
    page_icon="🏙️",
    layout="wide",
    initial_sidebar_state="expanded",
)

SHEET_ID = "1ODLdLJTUXReay6xfE_UTGO9XoP-iijXwMGa7tqtnm_E"
SHEET_NAME = "Liczby do aktualizacji"
WARSAW_SHEET = "Aglomeracja Warszawy"


def sheet_csv_url(sheet_name: str) -> str:
    encoded = urllib.parse.quote(sheet_name)
    return (
        f"https://docs.google.com/spreadsheets/d/{SHEET_ID}"
        f"/gviz/tq?tqx=out:csv&sheet={encoded}"
    )


CSV_URL = sheet_csv_url(SHEET_NAME)
WARSAW_CSV_URL = sheet_csv_url(WARSAW_SHEET)

AGGREGATE_CITIES = {
    "Konurbacja Trójmiasta (od Wejherowa do Pruszcza)",
    "Stare Trójmiasto",
    "Małe Trójmiasto",
}
PRZYPIS_FRAGMENTS = [
    "Korzystałem", "Ilustrowany przewodnik", "jego dzieje", "Wolfram Alfa",
    "Włodzimierz Obraniak", "LUDNOŚĆ ŁODZI", "Sopot i okolice",
    "Franciszek Mamuszka", "Małkowski", "Świat w liczbach",
    "Wikipedia Warszawa", "Marian Kukiel", "Rozwój miast w Polsce",
    "Ludność i powierzchnia", "ministerstwa rozwoju",
]
FOREIGN_MARKERS = ["(UA)", "(LIT)", "(BIA)", "(RUS)", "(DE)", "(CZ)", "(SK)"]

CITY_GROUPS = {
    "Trójmiasto": ["Gdańsk", "Sopot", "Gdynia"],
    "Małe Trójmiasto": ["Wejherowo", "Reda", "Rumia"],
    "Aglomeracja Warszawy": [],
    "GOP (Górny Śląsk)": [
        "Katowice", "Sosnowiec", "Gliwice", "Zabrze", "Bytom",
        "Ruda Śląska", "Tychy", "Dąbrowa Górnicza", "Chorzów", "Jaworzno",
        "Mysłowice", "Siemianowice Śląskie", "Tarnowskie Góry",
        "Piekary Śląskie", "Będzin", "Świętochłowice", "Knurów",
        "Mikołów", "Czeladź",
    ],
    "Aglomeracja Łódzka": [
        "Łódź", "Pabianice", "Zgierz", "Aleksandrów Łódzki",
        "Konstantynów Łódzki", "Ozorków", "Głowno", "Koluszki",
        "Brzeziny", "Tuszyn", "Rzgów", "Stryków", "Lutomiersk",
    ],
}

# ---------------------------------------------------------------------------
# Wygląd
# ---------------------------------------------------------------------------
st.markdown(
    """
    <style>
      @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
      html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
      .stApp { background: #f5f7fb; }
      [data-testid="stHeader"] { background: rgba(245,247,251,.88); }
      .block-container { padding-top: 1.65rem; padding-bottom: 3rem; max-width: 1500px; }
      h1, h2, h3 { font-family: 'Manrope', sans-serif; letter-spacing: -.035em; color: #15243b; }
      h1 { font-weight: 800; font-size: clamp(2rem, 3vw, 2.8rem); }
      h2 { font-weight: 750; }
      [data-testid="stMetric"] {
        background: #fff; border: 1px solid #e7ebf2; border-radius: 16px;
        padding: 17px 19px; box-shadow: 0 3px 12px rgba(22,39,66,.035);
      }
      [data-testid="stMetricLabel"] { color: #64748b; font-weight: 600; }
      [data-testid="stMetricValue"] { color: #172b4d; font-family: 'Manrope', sans-serif; }
      [data-testid="stTabs"] button { font-weight: 650; }
      [data-testid="stSidebar"] { background: #fff; border-right: 1px solid #e7ebf2; }
      div[data-testid="stAlert"] { border-radius: 12px; }
      .hero {
        background: linear-gradient(115deg, #102b50 0%, #174c78 58%, #247c91 100%);
        border-radius: 22px; padding: 27px 30px; color: white; margin-bottom: 22px;
        box-shadow: 0 12px 30px rgba(18,55,88,.13);
      }
      .hero-kicker { color: #b9d8e8; text-transform: uppercase; letter-spacing: .13em;
        font-size: .72rem; font-weight: 700; margin-bottom: 8px; }
      .hero-title { font-family: 'Manrope', sans-serif; font-size: clamp(1.55rem, 3vw, 2.25rem);
        line-height: 1.15; font-weight: 800; letter-spacing: -.04em; }
      .hero-copy { color: #d7e8f1; margin-top: 9px; font-size: .96rem; }
      .section-note { color: #64748b; font-size: .9rem; margin-top: -.45rem; }
      .stPlotlyChart { background: white; border: 1px solid #e7ebf2; border-radius: 16px; padding: 8px; }
      footer { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Dane i parsery
# ---------------------------------------------------------------------------
def is_foreign_city(name: str) -> bool:
    return any(marker in str(name) for marker in FOREIGN_MARKERS)


def is_przypis(name: str) -> bool:
    return any(fragment in str(name) for fragment in PRZYPIS_FRAGMENTS)


def parse_year(value):
    if pd.isna(value) or not str(value).strip():
        return None, False
    original = str(value).replace("\xa0", " ").strip()
    approximate = bool(re.search(r"(?i)(około|ok\.|ok|~)", original))
    normalized = re.sub(r"(?<=\d)[,\s\u202f\u2009]+(?=\d)", "", original)

    date_match = re.search(r"(\d{1,2})\.(\d{1,2})\.(\d{3,4})", normalized)
    if date_match:
        year = int(date_match.group(3))
        if 800 <= year <= 2100:
            return year, approximate

    candidates = re.findall(r"\d{3,4}", normalized)
    for candidate in reversed(candidates):
        year = int(candidate)
        if 800 <= year <= 2100:
            return year, approximate

    centuries = {
        "XX": 20, "XIX": 19, "XVIII": 18, "XVII": 17, "XVI": 16,
        "XV": 15, "XIV": 14, "XIII": 13, "XII": 12, "XI": 11,
        "X": 10, "IX": 9, "VIII": 8, "VII": 7, "VI": 6,
        "V": 5, "IV": 4, "III": 3, "II": 2, "I": 1,
    }
    lower = original.lower()
    for roman, century in centuries.items():
        if re.search(rf"\b{roman.lower()}\b", lower):
            midpoint = (century - 1) * 100 + 50
            if "ii poł" in lower or "2 poł" in lower:
                return midpoint + 25, True
            if "pocz" in lower or "i poł" in lower or "1 poł" in lower:
                return midpoint - 25, True
            if "koniec" in lower:
                return midpoint + 40, True
            return midpoint, True
    return None, False


def parse_population(value) -> Optional[int]:
    """Odczytuje liczbę mieszkańców, ignorując separatory tysięcy i przypisy."""
    if pd.isna(value):
        return None
    raw = str(value).replace("\xa0", " ").strip()
    if not raw or raw.lower() == "nan":
        return None
    raw = re.sub(r"\[.*?\]", "", raw)
    raw = re.sub(r"(?i)(około|ok\.|ok|~)", "", raw)
    # Wartość ludności jest całkowita; przecinki, kropki i spacje traktujemy
    # jako separatory zapisu, a nie część dziesiętną.
    digits = re.sub(r"\D", "", raw)
    if not digits:
        return None
    try:
        number = int(digits)
        return number if number > 0 else None
    except ValueError:
        return None


@st.cache_data(ttl=3600, show_spinner=False)
def load_warsaw_cities():
    try:
        frame = pd.read_csv(WARSAW_CSV_URL, header=None, dtype=str)
        return [
            str(value).strip()
            for value in frame.iloc[:, 0].tolist()
            if str(value).strip() not in ("", "nan")
        ]
    except Exception:
        return []


@st.cache_data(ttl=3600, show_spinner=False)
def load_data():
    frame = pd.read_csv(CSV_URL, header=None, dtype=str)
    if frame.empty:
        raise ValueError("Arkusz z danymi jest pusty.")

    date_row = frame.iloc[0].tolist()
    year_columns = {}
    for index, value in enumerate(date_row):
        if index == 0:
            continue
        year, approximate = parse_year(value)
        if year is not None:
            year_columns[index] = (year, approximate)

    records = []
    for _, row in frame.iloc[1:].iterrows():
        city = str(row.iloc[0]).strip()
        if (
            not city or city == "nan" or city in AGGREGATE_CITIES
            or is_przypis(city)
        ):
            continue
        for column, (year, approximate) in year_columns.items():
            if column >= len(row):
                continue
            population = parse_population(row.iloc[column])
            if population is None:
                continue
            records.append({
                "Miasto": city,
                "Rok": year,
                "Approx": approximate,
                "Ludność": population,
                "Zagraniczne": is_foreign_city(city),
            })

    result = pd.DataFrame(records)
    if result.empty:
        return result, date_row
    result["Rok_Label"] = result.apply(
        lambda item: f"~{item['Rok']}" if item["Approx"] else str(item["Rok"]),
        axis=1,
    )
    return result.sort_values(["Miasto", "Rok"]), date_row


def nearest_observation(data: pd.DataFrame, target_year: int, tolerance: int):
    """Jeden pomiar na miasto: najbliższy rok, przy remisie nowszy pomiar."""
    subset = data.copy()
    subset["Odchylenie"] = (subset["Rok"] - target_year).abs()
    subset = subset[subset["Odchylenie"] <= tolerance]
    return (
        subset.sort_values(
            ["Miasto", "Odchylenie", "Rok"],
            ascending=[True, True, False],
        )
        .drop_duplicates("Miasto")
        .copy()
    )


def polish_number(value) -> str:
    return f"{int(value):,}".replace(",", " ")


# ---------------------------------------------------------------------------
# Pobranie danych
# ---------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
      <div class="hero-kicker">Atlas demograficzny</div>
      <div class="hero-title">Ludność miast Polski<br>na przestrzeni wieków</div>
      <div class="hero-copy">Porównuj rozwój miast, obserwuj zmiany ich pozycji
      i sprawdzaj historyczne dane demograficzne.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

try:
    with st.spinner("Pobieram dane historyczne…"):
        df, _date_row = load_data()
        warsaw_cities = load_warsaw_cities()
except Exception as error:
    st.error("Nie udało się pobrać danych z arkusza Google Sheets.")
    st.caption(f"Szczegóły: {error}")
    st.stop()

if df.empty:
    st.error("Źródło danych nie zawiera rozpoznanych pomiarów.")
    st.stop()

if warsaw_cities:
    CITY_GROUPS["Aglomeracja Warszawy"] = warsaw_cities
else:
    st.sidebar.warning("Nie udało się odczytać listy miast aglomeracji warszawskiej.")

df_pl = df[~df["Zagraniczne"]].copy()
all_years = sorted(int(year) for year in df["Rok"].unique())

# ---------------------------------------------------------------------------
# Panel filtrów
# ---------------------------------------------------------------------------
st.sidebar.markdown("## Ustawienia analizy")
show_foreign = st.sidebar.toggle(
    "Uwzględnij miasta zagraniczne", value=False, key="show_foreign"
)
source = df if show_foreign else df_pl
city_pool = sorted(source["Miasto"].unique())

if "global_cities" not in st.session_state:
    st.session_state["global_cities"] = []


def apply_group():
    group = st.session_state.get("global_group", "— wybierz grupę —")
    if group != "— wybierz grupę —":
        st.session_state["global_cities"] = [
            city for city in CITY_GROUPS.get(group, []) if city in set(city_pool)
        ]
        st.session_state["global_group"] = "— wybierz grupę —"


st.sidebar.selectbox(
    "Szybki wybór grupy",
    ["— wybierz grupę —"] + list(CITY_GROUPS),
    key="global_group",
    on_change=apply_group,
)
selected = st.sidebar.multiselect(
    "Miasta do analizy",
    options=city_pool,
    key="global_cities",
    placeholder="Wpisz nazwę miasta…",
)
if selected:
    st.sidebar.caption(f"Wybrano: {len(selected)} miast")
else:
    st.sidebar.info("Wybierz miasta, aby zobaczyć wykresy i porównania.")

st.sidebar.divider()
st.sidebar.caption("Dane: arkusz Google Sheets · odświeżanie pamięci podręcznej co godzinę")
if st.sidebar.button("Odśwież dane", use_container_width=True):
    st.cache_data.clear()
    st.rerun()

# ---------------------------------------------------------------------------
# Główne wskaźniki
# ---------------------------------------------------------------------------
latest_year = max(all_years)
latest = nearest_observation(source, latest_year, 0)
latest_total = int(latest["Ludność"].sum()) if not latest.empty else 0
latest_city_count = int(latest["Miasto"].nunique())
foreign_count = int(df[df["Zagraniczne"]]["Miasto"].nunique())

m1, m2, m3, m4 = st.columns(4)
m1.metric("Miasta w zbiorze", polish_number(source["Miasto"].nunique()))
m2.metric("Dostępne pomiary", polish_number(len(source)))
m3.metric(f"Suma ludności · {latest_year}", polish_number(latest_total))
m4.metric("Miasta zagraniczne", polish_number(foreign_count))

st.markdown("")
overview, compare, movement, ranking = st.tabs(
    ["Przegląd", "Porównanie miast", "Zmiana pozycji", "Ranking"]
)

# ---------------------------------------------------------------------------
# Przegląd
# ---------------------------------------------------------------------------
with overview:
    left, right = st.columns([1.45, 1])
    with left:
        st.subheader("Największe miasta w najnowszym wspólnym roku")
        st.markdown(
            '<p class="section-note">Ranking obejmuje miasta z pomiarem dokładnie z wybranego roku.</p>',
            unsafe_allow_html=True,
        )
        overview_year = st.selectbox(
            "Rok zestawienia",
            options=sorted(all_years, reverse=True),
            key="overview_year",
        )
        overview_data = nearest_observation(source, overview_year, 0)
        if not overview_data.empty:
            top = overview_data.nlargest(12, "Ludność").sort_values("Ludność")
            fig = px.bar(
                top, x="Ludność", y="Miasto", orientation="h",
                text="Ludność", color="Ludność",
                color_continuous_scale=["#b9d8e8", "#247c91", "#102b50"],
                labels={"Ludność": "Liczba mieszkańców", "Miasto": ""},
            )
            fig.update_traces(
                texttemplate="%{x:,.0f}", textposition="outside",
                hovertemplate="%{y}<br><b>%{x:,.0f}</b> mieszkańców<extra></extra>",
                cliponaxis=False,
            )
            fig.update_layout(
                height=480, showlegend=False, coloraxis_showscale=False,
                margin=dict(l=8, r=55, t=15, b=10),
                xaxis=dict(showgrid=True, gridcolor="#edf1f6", zeroline=False),
                yaxis=dict(showgrid=False),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Brak pomiarów dokładnie z tego roku.")
    with right:
        st.subheader("Co znajduje się w zbiorze?")
        st.markdown(
            '<p class="section-note">Zakres danych i dostępność pomiarów.</p>',
            unsafe_allow_html=True,
        )
        st.metric("Najstarszy rok", min(all_years))
        st.metric("Najnowszy rok", max(all_years))
        st.metric("Liczba lat z danymi", len(all_years))
        st.metric("Miasta z Polski", df_pl["Miasto"].nunique())
        if not selected:
            st.info("Wybierz miasta w panelu bocznym, aby przejść do porównań.")
        else:
            selected_data = source[source["Miasto"].isin(selected)]
            st.markdown("**Wybrane miasta**")
            st.dataframe(
                selected_data.groupby("Miasto").agg(
                    Pomiary=("Rok", "count"),
                    Pierwszy_rok=("Rok", "min"),
                    Ostatni_rok=("Rok", "max"),
                ).rename(columns={
                    "Pomiary": "Pomiary",
                    "Pierwszy_rok": "Od",
                    "Ostatni_rok": "Do",
                }),
                use_container_width=True,
            )

# ---------------------------------------------------------------------------
# Porównanie miast
# ---------------------------------------------------------------------------
with compare:
    st.subheader("Jak zmieniała się liczba mieszkańców?")
    st.markdown(
        '<p class="section-note">Wybierz miasta w panelu bocznym. Przybliżone daty są oznaczone znakiem ~.</p>',
        unsafe_allow_html=True,
    )
    year_range = st.slider(
        "Zakres lat",
        min_value=min(all_years),
        max_value=max(all_years),
        value=(min(all_years), max(all_years)),
        key="compare_years",
    )
    if selected:
        subset = source[
            source["Miasto"].isin(selected)
            & source["Rok"].between(year_range[0], year_range[1])
        ].copy()
        if not subset.empty:
            fig = px.line(
                subset, x="Rok", y="Ludność", color="Miasto", markers=True,
                custom_data=["Rok_Label"],
                labels={"Ludność": "Liczba mieszkańców", "Rok": "Rok"},
            )
            fig.update_traces(
                hovertemplate="%{fullData.name}<br><b>%{y:,.0f}</b> mieszkańców"
                " · %{customdata[0]}<extra></extra>",
                marker=dict(size=6),
                line=dict(width=2.7),
            )
            fig.update_layout(
                hovermode="x unified", height=570,
                margin=dict(l=10, r=15, t=20, b=10),
                legend_title_text="Miasto",
                xaxis=dict(showgrid=False),
                yaxis=dict(showgrid=True, gridcolor="#edf1f6", rangemode="tozero"),
            )
            st.plotly_chart(fig, use_container_width=True)
            st.download_button(
                "Pobierz dane tego porównania (CSV)",
                data=subset.to_csv(index=False).encode("utf-8-sig"),
                file_name="porownanie-miast.csv",
                mime="text/csv",
            )
        else:
            st.info("Brak danych dla wybranych miast w tym zakresie lat.")
    else:
        st.info("Wybierz co najmniej jedno miasto w panelu bocznym.")

# ---------------------------------------------------------------------------
# Zmiana pozycji w rankingu
# ---------------------------------------------------------------------------
with movement:
    st.subheader("Jak zmieniała się pozycja miast?")
    st.markdown(
        '<p class="section-note">Pozycja jest liczona względem wszystkich miast uwzględnionych w zbiorze, '
        'a nie tylko względem zaznaczonej listy.</p>',
        unsafe_allow_html=True,
    )
    rank_range = st.slider(
        "Zakres lat na wykresie",
        min_value=min(all_years),
        max_value=max(all_years),
        value=(min(all_years), max(all_years)),
        key="rank_years",
    )
    tolerance_rank = st.slider(
        "Maksymalna różnica między rokiem a pomiarem (lata)",
        min_value=0, max_value=50, value=15, key="rank_tolerance",
    )
    if selected:
        years = [year for year in all_years if rank_range[0] <= year <= rank_range[1]]
        records = []
        for year in years:
            sample = nearest_observation(source, year, tolerance_rank)
            if sample.empty:
                continue
            sample["Pozycja"] = sample["Ludność"].rank(
                ascending=False, method="min"
            )
            sample["Rok wykresu"] = year
            records.append(sample)
        if records:
            plot_data = pd.concat(records, ignore_index=True)
            plot_data = plot_data[plot_data["Miasto"].isin(selected)]
            if not plot_data.empty:
                fig = px.line(
                    plot_data, x="Rok wykresu", y="Pozycja",
                    color="Miasto", markers=True,
                    custom_data=["Rok", "Rok_Label", "Ludność"],
                    labels={"Pozycja": "Miejsce w rankingu"},
                )
                fig.update_traces(
                    hovertemplate="%{fullData.name}<br>Pozycja: <b>%{y:.0f}</b>"
                    "<br>Pomiar: %{customdata[1]} · %{customdata[2]:,.0f} mieszkańców"
                    "<extra></extra>",
                    marker=dict(size=6),
                )
                fig.update_layout(
                    yaxis=dict(autorange="reversed", dtick=1),
                    xaxis=dict(showgrid=False),
                    height=580, hovermode="x unified",
                    margin=dict(l=10, r=15, t=20, b=10),
                )
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Brak pomiarów wybranych miast w zadanym zakresie.")
        else:
            st.info("Nie znaleziono pomiarów w zadanym zakresie tolerancji.")
    else:
        st.info("Wybierz miasta w panelu bocznym.")

# ---------------------------------------------------------------------------
# Ranking
# ---------------------------------------------------------------------------
with ranking:
    st.subheader("Porównanie wielkości miast")
    st.markdown(
        '<p class="section-note">Dla każdego miasta wybierany jest najbliższy dostępny pomiar '
        'w zadanej tolerancji. Przy takim samym dystansie preferowany jest nowszy rok.</p>',
        unsafe_allow_html=True,
    )
    c1, c2 = st.columns([1, 1])
    with c1:
        target_year = st.selectbox(
            "Rok odniesienia",
            options=sorted(all_years, reverse=True),
            key="bar_year",
        )
    with c2:
        tolerance = st.slider(
            "Tolerancja pomiaru (lata)",
            min_value=0, max_value=50, value=15, key="bar_tolerance",
        )
    if selected:
        ranking_data = source[source["Miasto"].isin(selected)]
        ranked = nearest_observation(ranking_data, target_year, tolerance)
        if not ranked.empty:
            ranked = ranked.sort_values("Ludność", ascending=True)
            ranked["Rok pomiaru"] = ranked["Rok_Label"]
            fig = px.bar(
                ranked, x="Ludność", y="Miasto", orientation="h",
                color="Ludność", text="Ludność",
                custom_data=["Rok pomiaru"],
                color_continuous_scale=["#b9d8e8", "#247c91", "#102b50"],
                labels={"Ludność": "Liczba mieszkańców", "Miasto": ""},
            )
            fig.update_traces(
                texttemplate="%{x:,.0f}", textposition="outside",
                hovertemplate="%{y}<br><b>%{x:,.0f}</b> mieszkańców"
                "<br>Rok pomiaru: %{customdata[0]}<extra></extra>",
                cliponaxis=False,
            )
            fig.update_layout(
                yaxis=dict(showgrid=False),
                xaxis=dict(showgrid=True, gridcolor="#edf1f6", zeroline=False),
                height=max(420, len(ranked) * 34),
                showlegend=False, coloraxis_showscale=False,
                margin=dict(l=10, r=60, t=15, b=10),
            )
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(
                ranked[["Miasto", "Rok pomiaru", "Ludność"]]
                .sort_values("Ludność", ascending=False)
                .assign(Ludność=lambda frame: frame["Ludność"].map(polish_number)),
                use_container_width=True,
                hide_index=True,
            )
        else:
            st.info("Brak pomiarów wybranych miast w wybranej tolerancji.")
    else:
        st.info("Wybierz miasta w panelu bocznym.")

st.divider()
st.caption(
    "Ludność miast Polski · Dane źródłowe pochodzą z arkusza Google Sheets. "
    "Wartości przybliżone i daty historyczne zachowują oznaczenia źródłowe."
)

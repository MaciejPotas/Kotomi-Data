# Liczenie męskoosobowe w Content 76

Baza to Content 75 (`c6a9c86`) i Kotomi `3d3fa31`. Dokument stanowi kontynuację
zgłoszenia `CONSTRUCTION-98296b52207b`. Wcześniejszy audyt uzgodnień opisuje formy
dostępne w swojej rewizji bazowej. [Audyt uzgodnień](polish_agreement_audit.md)

| Zarejestrowane słowniki | Inwentaryzacja i decyzja |
| --- | --- |
| Rzeczowniki (119) | Wpisy męskoosobowe w liczbie pojedynczej `friend`, `teacher`, `roujin`, `programmer`, `ani`, `oniisan`, `otouto`, `oya`, `shinyuu`, `nikushin`, `aruji`, `shujin_husband`, `shujin_owner`, `sofu`, `sosen`, `senzo` miały siedem przypadków i oba kompletne profile liczenia. Frazy wielowyrazowe zachowują zgodę w każdej zapisanej formie. |
| Rzeczowniki męskoosobowe w liczbie mnogiej (ujęte powyżej) | `fukei` (*opiekunowie*) pozwala liczyć poszczególne osoby. Otrzymuje klasę `person` z oboma profilami i nie dopuszcza ilości jeden. `ryoushin` (*rodzice*, oboje rodzice) oraz `sofubo` (*dziadkowie*, łącznie z babciami) zachowują znaczenia zbiorowe. Pojedyncze osoby można liczyć przy użyciu haseł `oya` i `sofu`. Znaczenie pary lub grupy mieszanej wymagałoby liczebnika zbiorowego lub konstrukcji liczącej grupy. |
| Liczebniki (11) | `one` był kompletny. `two`, `three`, `four`, `five`, `six`, `seven`, `eight`, `nine`, `ten` i `twenty` otrzymują wołacz męskoosobowy. Zapisane wcześniej mianownik i biernik rozróżniają liczenie męskoosobowe, a wspólne formy przypadków zależnych są poprawne. Słownik nie zawiera haseł dla 12 i 22. |
| Pytajniki (22) | `how_many` otrzymuje odmianę przez przypadki i formy męskoosobowe z zachowaniem `quantity_symbol="how_many"`. Pozostałe 21 haseł ma odrębne intencje. Pytajniki przydawkowe miały wymagane uzgodnienia. `nannin`, `ikutsu` i `nansai` oznaczają całe frazy pytajne o osobnych intencjach. |
| Przymiotniki (94) i określniki (6) | Wszystkie 94 przymiotniki oraz przydawkowe `kono`, `sono`, `ano` miały siedem form dla klasy męskoosobowej w liczbie mnogiej. `kore`, `sore`, `are` to formy samodzielne. |
| Czasowniki (125), kopula (1), liczniki (23) | Katalog egzystencjalny aplikacji dostarcza dla `iru` orzeczenia pojedyncze, mnogie męskoosobowe i bezosobowe. `kuru` i inne dopuszczone czasowniki w przydawkowym pytaniu o liczbę osób używają zapisanej zgody z rodzajem nijakim. Japońska kopula i liczniki pełnią dotychczasowe role. |
| Łączniki (7), przysłówki (16), wyrażenia (2) | Te hasła nie odmieniają się w zależności od liczonego rzeczownika. |

Pięć wzorców egzystencjalnych z audytu i `Przydawki / Liczba osób` korzysta ze
wspólnego silnika. Godzina, wiek, częstotliwość i piętro używają wartości
liczbowych albo samodzielnego `how_many`. `fukei` i `sofubo` zachowują odwołania
w lekcjach. Dotychczasowe profile quizów i konteksty zawierają wymagane wiązania.

Uruchom kontrolę produkcyjną z katalogu aplikacji poleceniem
`python data/tools/validate_masculine_counting.py --kotomi .`. Sprawdza ona pełną
walidację projektu, zapisane pola, użycie danych we wzorcach, podgląd, wspólne
generowanie, renderowanie wiązań i dostępność quizów. Ograniczone testy aplikacji
obejmują 12 i 22, właścicieli brakujących pól i dokładną enumerację dwóch grup.
Składnię 2–4 i liczebników wielowyrazowych opisuje [Rada Języka Polskiego](https://rjp.pan.pl/skladnia-liczebnikow/),
a liczebniki zbiorowe objaśniają [podstawy teoretyczne SGJP](https://sgjp.pl/static/pdf/Podstawy_teoretyczne_SGJP.pdf?1656689783=#page=70).

Opublikuj Content 76 z Kotomi Application 1.1.16. Najpierw przejrzyj i scal Data,
następnie zweryfikuj gitlink i oba manifesty aplikacji dla przejrzanej pary.
Obowiązują dotychczasowy katalog Quiz i format manifestu Content.

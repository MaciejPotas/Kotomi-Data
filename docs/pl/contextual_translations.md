# Tłumaczenia kontekstowe w Content 76

## Zakres i wynik audytu

Sprawdzono wszystkie zarejestrowane słowniki na bazie `c6a9c86`. Przed zmianą były 34 atrybuty na formach i jeden na haśle, wszystkie w `dictionaries/verbs.xml`. Przeanalizowano 15 istniejących form każdego z czterech czasowników, 60 form łącznie. Wymowa, pisownia, identyfikatory i odwołania lekcji pozostały zachowane. Dodano warianty do 53 form i czterech haseł.

| Czasownik | Znaczenie i rekcja | Zmienione formy |
| --- | --- | --- |
| `hanashiau` 話し合う | Wspólna rozmowa lub dyskusja. Rozmówcę określa `companion`, japońskie と i polskie `z_instrumental`. Dodano rolę podmiotu dla osób. Dla jawnego pojedynczego podmiotu bez wskazanego rozmówcy polskie „rozmawia” zostawia rozmówcę domyślnego. | Osiem zwykłych form, `te_form`, `potential`, `causative`, `tara`, `volitional`, `imperative`. Forma bierna nadal opisuje omawiany temat. |
| `kariru` 借りる | Pożyczać od kogoś. Źródło używa に oraz `od_genitive`. | Osiem zwykłych form, `te_form`, `potential`, `tara`, `volitional`, `imperative`. |
| `kasu` 貸す | Pożyczać komuś. Odbiorca używa に oraz `dative`. | Osiem zwykłych form, `te_form`, `potential`, `tara`, `volitional`, `imperative`. |
| `ageru_give` あげる | Dawać komuś. Odbiorca używa に oraz `dative`. | Osiem zwykłych form, `te_form`, `potential`, `tara`, `volitional`, `imperative`. |

Osiem zwykłych form to `dictionary`, `polite_nonpast`, `plain_negative`, `polite_negative`, `past_plain`, `past_polite`, `past_negative_plain` i `past_negative_polite`. W `tara` formy `kariru`, `kasu` i `ageru_give` oddają warunek dotyczący konkretnej czynności („jeśli pożyczę”, „jeśli dam”). Formom `passive` i `causative` tych trzech czasowników nie przypisano aktywnego wariantu argumentu. Zmiana strony może zmienić funkcję uczestnika, a opublikowany wzorzec z `target` korzysta z ośmiu zwykłych form.

Warianty zawierają pełny polski tekst. Dodawanie wariantu dla istniejącej roli odbywa się w słowniku lub przez Studio, zgodnie z kontraktem Kotomi opisanym w `docs/contextual_translations.md`. Sprzeczne wartości pola w równorzędnych kombinacjach wymagają bardziej szczegółowego wariantu.

## Przykłady z silnika

| Przed zmianą | Po zmianie | Japoński |
| --- | --- | --- |
| mama rozmawiała ze sobą z starszą siostrą. | mama rozmawiała ze starszą siostrą. | おかあさんはあねとはなしあった。 |
| rodzice rozmawiali ze sobą z starszą siostrą. | rodzice rozmawiali ze starszą siostrą. | りょうしんはあねとはなしあった。 |
| Z kim rozmawia ze sobą mama? | Z kim rozmawia mama? | おかあさんはだれとはなしあうの？ |
| mama pożycza od kogoś od starszej siostry. | mama pożycza od starszej siostry. | おかあさんはあねにかりる。 |
| mama pożycza komuś starszej siostrze. | mama pożycza starszej siostrze. | おかあさんはあねにかす。 |
| mama nie daje komuś starszej siostrze. | mama nie daje starszej siostrze. | おかあさんはあねにあげない。 |

Zweryfikowano również „rozmawiamy ze sobą” bez jawnego rozmówcy i „rozmawiam z mamą” z jawnym rozmówcą. Dane produkcyjne i wzorce diagnostyczne dały 63 porównania podglądu i renderowania z ustalonymi wiązaniami. Zmieniło się 49 polskich wyników. Istniejący skrypt `tools/validate_target_c32.py` zweryfikował po 1 670 realizacji dla każdej z ośmiu form wzorca `Czasownik z target`, razem 13 360. Walidator repozytorium przeszedł.

Oddzielny audyt `pattern_realization_audit.py` przeskanował 114 konstrukcji dla każdego z czterech czasowników. Potwierdził 43 888 zależności bez błędów danych. Przy limitach 400 wiązań i 3 000 węzłów na zakres część kombinacji pozostała niezweryfikowana. Do pełnej enumeracji nie wliczono generowanych zakresów liczbowych, których audyt nie rozwija.

## Aktualizacja

Content 76 używa manifestu 4 i wymaga Kotomi 1.1.16 lub nowszego na Desktop i Mobile. Starszy klient odrzuca ten format przed pobraniem plików. Kompatybilna aplikacja nadal wczytuje poprzedni Content. Dwa PR zachowują kolejność integracji Kotomi-Data, następnie Kotomi z aktualnym wskaźnikiem `data`. Przed udostępnieniem aktualizacji użytkownikom przygotuj zgodną aplikację na obu platformach.

Znaczenie i przykład konstrukcji 話し合う zweryfikowano w [słowniku Kenkyūsha](https://dl.kenkyusha.co.jp/info/mihon_hoka/7674-5024-fukugoudoushi-B5.pdf#page=2). Dobór „z” i „ze” sprawdzono w [Poradni Językowej UŁ](https://www.poradnia-jezykowa.uni.lodz.pl/szczegoly/ze).

## Ponowny audyt po review

Przejrzano te same 60 form oraz 125 haseł w słowniku czasowników pod kątem tłumaczeń z wpisanym na stałe uczestnikiem. W zwykłych, modalnych i warunkowych formach, które zachowują rolę strony czynnej, jedynymi potwierdzonymi przypadkami były cztery wcześniej zmigrowane czasowniki. Zmieniono formę `tara` czasownika `hanashiau` na „jeśli porozmawiamy ze sobą” i pełne warianty z jawnym rozmówcą. Hasło `how_many` otrzymało formy dopełniaczowe „ile” i „ilu” dla jawnego `agree:@...`, z własnymi wartościami dla klas męskoosobowych. Opublikowane wzorce nie zostały rozszerzone o przykłady akceptacyjne.

Siedem form bez wariantu sprawdzono według funkcji argumentu. Bierne `hanashiau` opisuje omawiany temat i nie zawiera w tłumaczeniu domyślnego rozmówcy. Bierne i kauzatywne `kariru`, `kasu` i `ageru_give` mają inną relację uczestników albo odrębny podmiot powodujący czynność. Opublikowany wzorzec z `target` nie używa tych form. Określenie źródła lub odbiorcy w nowym wzorcu biernym wymaga świadomej decyzji o jego roli.

Warianty o tej samej szczegółowości mogą współdzielić identyczne wartości i uzupełniające się klasy. Sprzeczne wartości tego samego pola wymagają dokładniejszego wariantu. Brak wartości po aktywacji kontekstu zgłasza brak danych. `fallback="base"` stanowi jawną zgodę na zwykłą realizację brakującego pola.

Dodatkowe wzorce diagnostyczne potwierdziły wszystkie 12 zdań akceptacyjnych w podglądzie i renderowaniu z ustalonymi wiązaniami. Rzeczowniki ‘tata’ i ‘przyjaciele’ w liczbie mnogiej były lokalnymi fixture diagnostycznymi. Zweryfikowane wyjścia obejmują „Ilu przyjaciół rozmawia z nauczycielem?” i „Komu mama dała książkę?”.

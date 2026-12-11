# Integralność językowa i odpowiedzialność gramatyczna

Poradnik dotyczy zmian słowników, lokalnego słownictwa lekcji, kontekstów, wzorców i powiązanych danych Content. Obowiązkowe zasady zawiera [AGENTS.md](../../AGENTS.md).

## Oddziel znaczenie leksykalne od konstrukcji

| Warstwa | Odpowiedzialność |
| --- | --- |
| Wpis słownikowy | Rzeczywiste znaczenie, odczyt, pisownia, klasyfikacja i właściwe metadane leksykalne. |
| Zapisane formy i warianty kontekstowe | Poprawne wartości zgodne z istniejącym kontraktem form lub tłumaczeń kontekstowych, bez wymyślonych wartości zastępczych. |
| Wzorce i mechanizmy gramatyczne | Składanie zdań, japońskie partykuły, przypadek, uzgodnienie, rekcja i relacje semantyczne w języku instrukcji, zgodnie z istniejącą odpowiedzialnością. |

Postać kanoniczną określa schemat danego słownika; nie zastępuj obsługiwanych form samymi tematami wyrazów. Utrwalone wyrażenie może prawidłowo zawierać elementy gramatyczne. Na przykład しかたがない (仕方がない) jest utrwalonym wyrażeniem, a polskie `bać się` zawiera element zwrotny. Lista zakazanych końcówek nie wystarcza do ustalenia poprawności leksykalnej.

## Przykłady i antywzorce

- Jeżeli zamierzonym wpisem jest ちかく (近く), oznaczające w odpowiednim kontekście „blisko” lub „okolica”, nie zapisuj ちかくに jako wartości kanonicznej tylko dlatego, że bieżący wzorzec wymaga に. Porównaj 近くに住んでいます, 近くで買いました oraz 駅の近く. Są to przykłady językowe, a nie deklaracja, że jeden istniejący schemat słownika Kotomi obsługuje wszystkie trzy funkcje lub że trzeba dodać konkretny wpis.
- Nie zapisuj ほんを zamiast ほん tylko po to, aby wyrazić dopełnienie, ani „do szkoły” zamiast znaczenia kanonicznego „szkoła” tylko po to, aby wyrazić cel ruchu. Użyj istniejących kontraktów konstrukcji i realizacji.
- Nie przypisuj nieprawdziwych kategorii semantycznych, nie usuwaj uzasadnionych ograniczeń ani nie duplikuj wpisów dla każdej partykuły lub wzorca, aby uzyskać pożądany wynik. Odrębne znaczenia i rzeczywiście różne funkcje gramatyczne mogą uzasadniać oddzielne wpisy, jeśli model je przewiduje.
- Nie wymyślaj brakującej odmiany, tłumaczenia, odczytu ani metadanych semantycznych. W razie wątpliwości sprawdź wiarygodne źródła językowe oraz istniejący schemat, analogiczne wpisy i rzeczywistych konsumentów przed podjęciem decyzji.

## Lista kontrolna review

Dla każdego zmienianego wpisu lub kontraktu językowego wykonaj właściwe kontrole. Dostosuj zakres weryfikacji do ryzyka i zatwierdzonego zakresu zadania.

1. Ustal zamierzone znaczenie i właściwego właściciela problemu. Sprawdź istniejące dane i gramatykę przed ich zmianą.
2. Niezależnie od wygenerowanych zdań sprawdź znaczenia kanoniczne, kanę, kanji, romaji, jeśli występuje, klasyfikację, kategorie, właściwe formy i ograniczenia.
3. Sprawdź, czy element gramatyczny znajduje się w odpowiednim polu lub konstrukcji, zachowano utrwalone wyrażenia i nie wprowadzono obejść ani nieuzasadnionych duplikatów.
4. Zweryfikuj zamierzony wynik i odpowiednie alternatywne konteksty, w tym zwykłe użycie słownikowe, jeśli ma zastosowanie. Odróżnij sprawdzenie danych od rzeczywistej generacji. Sprawdź podwojone partykuły, błędne przypadki, nienaturalne sformułowania i niezamierzone zmiany kwalifikowania słów.
5. Przy zmianach systematycznych zinwentaryzuj wpisy i konsumentów. Przy ograniczonej poprawce zgłoś szersze znaleziska oddzielnie, zamiast po cichu rozszerzać zadanie.
6. Jeżeli architektura nie pozwala wyrazić poprawnego wyniku, zgłoś brakującą funkcjonalność, jej właściciela i propozycję generycznego rozwiązania. Nie oznaczaj nierozwiązanego obowiązkowego kryterium jako ukończone.

Stosuj małe niezależne fixtures w testach jednostkowych oraz istniejące oddzielne diagnostyki Content dla danych produkcyjnych. Raportuj dokładne kontrole, wyniki, wątpliwości i oczekujące sprawdzenia. Poprawny XML lub pojedyncze wygenerowane zdanie nie wystarczają jako dowód.

Zobacz [kontrakty słowników i słownictwa kontekstowego](context_vocabulary.md) oraz [tłumaczenia kontekstowe](contextual_translations.md).

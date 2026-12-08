"""Read-only acceptance checks for the shipped masculine-personal counting data."""

import argparse
from pathlib import Path
import random
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--kotomi', type=Path, required=True)
    args = parser.parse_args()
    sys.path.insert(0, str(args.kotomi.resolve()))
    from apps.grammar import logic as grammar
    from kotomi.application.generation_engine import SharedQuizEngine
    from kotomi.application.quiz_preflight import quiz_is_feasible
    from kotomi.application.quiz_project import QuizProject
    from kotomi.core.generation.compatibility import CompatibilityProbe
    from kotomi.core.generation.models import EngineRequest
    from kotomi.core.project.models import Symbolic
    from kotomi.languages import LanguageContext, registry

    manifest = Path(__file__).resolve().parents[1] / 'quiz_project.xml'
    project = QuizProject.load(manifest)
    assert project.validate() == []
    engine = SharedQuizEngine(project, rng=random.Random(23))
    language = project.instruction_language
    cases = language.capabilities.cases
    personal = {'masculine_personal', 'plural_masculine_personal'}
    personal_nouns = {noun.id: noun for noun in project.entities.values() if noun.agreement_class in personal}
    counted = {noun_id: noun for noun_id, noun in personal_nouns.items() if 'person' in noun.counting_classes}
    assert counted
    assert personal_nouns.keys() - counted.keys() == {'ryoushin', 'sofubo'}
    for noun in counted.values():
        for case in cases:
            assert noun.cases.get(case), (noun.id, case)
            for profile in ('few', 'many'):
                assert noun.counted_forms.resolve(profile, case), (noun.id, profile, case)
    for number in project.words['numbers'].values():
        for agreement in personal:
            for case in cases:
                assert language.agreement_value(number, agreement, case)
    for adjective in project.words['adjectives'].values():
        assert all(language.agreement_value(adjective, 'plural_masculine_personal', case) for case in cases)
    for word in project.words['demonstratives'].values():
        if word.agreement_forms.overrides:
            assert all(language.agreement_value(word, 'plural_masculine_personal', case) for case in cases)
    interrogative = project.words['interrogatives']['how_many']
    assert interrogative.quantity_identity == Symbolic('how_many')
    for noun_id in ('friend', 'fukei'):
        assert all(language.counted_question(interrogative, counted[noun_id], case) for case in cases)

    plain = 'Istnienie policzonych rzeczowników'
    described = 'Istnienie policzonych opisanych rzeczowników'
    question = 'Ile jest policzonych rzeczowników'
    described_question = 'Ile jest opisanych policzonych rzeczowników'
    two_groups = 'Dwie policzone grupy opisanych rzeczowników'
    relative = 'Przydawki / Liczba osób'
    numeric_probe = CompatibilityProbe(project, project.analyze_pattern(plain), 'dictionary')
    for noun_id in ('fukei', 'ryoushin', 'sofubo'):
        assert not numeric_probe.exists(word_choices={'number@count': 'one'},
                                        entity_choices={'noun@item': noun_id})

    def check(pattern, form, words, entities):
        value = project.build_preview(pattern, form_name=form, word_choices=words, entity_choices=entities)
        question_value = engine.build_question(EngineRequest(pattern, form_name=form,
            word_choices=words, entity_choices=entities))
        pair = value.source, value.answer
        assert (question_value.prompt, question_value.expected_answer) == pair
        assert project.render_bound_pattern(pattern, word_choices=value.words, entity_choices=value.entities,
            form_overrides=value.forms, context_pool=value.context_pool, context_option=value.context_option) == pair
        return value

    realizations = 0
    for noun in counted.values():
        entities = {'noun@item': noun.id}
        for number in project.number_sets['one_to_ten'].number_ids:
            if number == 'one' and noun.agreement_class == 'plural_masculine_personal':
                continue
            for form in ('dictionary', 'past_plain', 'plain_negative', 'past_negative_plain'):
                check(plain, form, {'number@count': number}, entities)
                realizations += 1
        for form in ('dictionary', 'past_plain'):
            counted_question = check(question, form, {'interrogative@amount': 'how_many'}, entities)
            assert counted_question.source.startswith('Ilu ') and 'なんにん' in counted_question.answer
            realizations += 1

    personal_words = {'adjective@quality': 'akai'}
    personal_noun = {'noun@item': 'friend'}
    examples = (
        check(described, 'past_plain', {**personal_words, 'number@count': 'two'}, personal_noun),
        check(described_question, 'past_plain', personal_words, personal_noun),
        check(two_groups, 'past_plain', {**personal_words, 'number@left_count': 'two',
                                         'number@right_count': 'five'}, personal_noun),
        check(relative, 'dictionary', {'verb@action': 'kuru'},
              {'noun@subject': 'friend', 'noun@destination': 'jimusitsu'}),
        check(relative, 'dictionary', {'verb@action': 'kuru'},
              {'noun@subject': 'mother', 'noun@destination': 'jimusitsu'}),
    )
    assert examples[0].source == 'Byli dwaj czerwoni przyjaciele.'
    assert examples[1].source == 'Ilu było czerwonych przyjaciół?'
    assert examples[2].source == 'Byli dwaj czerwoni przyjaciele, a obok było pięciu czerwonych przyjaciół.'
    assert (examples[3].source, examples[3].answer) == (
        'Ilu przyjaciół przychodzi do biura?', 'じむしつへくるともだちはなんにんですか。')
    assert examples[4].source == 'Ile mam przychodzi do biura?'
    for value in examples:
        print(f'{value.pattern_id}: {value.source} | {value.answer}')

    for profile, patterns in (('counting', (plain, described, question, described_question, two_groups)),
                              ('relative_clauses', (relative,))):
        try:
            grammar.configure_quiz_profile(profile, project=project)
            quiz = grammar.GrammarQuizEngine(manifest, random.Random(23), project=project)
            for pattern in patterns:
                word_filter = ('subject.id=friend;destination.id=jimusitsu;action.id=kuru'
                               if pattern == relative else 'item.id=friend')
                settings = grammar.GrammarQuizSettings(enabled_patterns=[pattern], enabled_forms=['past'],
                    polite_output=False, word_filter=word_filter)
                assert quiz_is_feasible(quiz, settings), pattern
                assert quiz.generate_question(settings).pattern_id == pattern
        finally:
            grammar.configure_quiz_profile('grammar', project=project)

    for pattern, words, answer in (
        ('Godzina zegarowa', {'number@count': 'number:3'}, 'さんじ'),
        ('Wiek', {'number@age': 'number:20'}, 'はたち'),
        ('Ile razy w miesiącu', {'interrogative@amount': 'how_many'}, '一か月になんかい？'),
        ('Liczba razy w miesiącu', {'number@count': 'number:500'}, '一か月に五百回'),
        ('Numer piętra', {'number@floor': 'number:3'}, 'さんがい'),
    ):
        assert check(pattern, '', words, {}).answer == answer, pattern

    default = QuizProject.load(manifest, language_context=LanguageContext(registry.create('default')))
    neutral = default.build_preview('Godzina zegarowa', word_choices={'number@count': 'number:3'})
    assert neutral.answer == 'さんじ'
    assert not default.words['interrogatives']['how_many'].agreement_forms.overrides
    print(f'{sum(map(len, project.words.values()))} words across {len(project.words)} dictionaries')
    print(f'{len(counted)} counted personal nouns and {realizations + len(examples)} source/target replays')
    print('Full project validation, six quiz preflights, five standalone counters and Default passed.')


if __name__ == '__main__':
    main()

from AI_Author.pipeline.authoring.beat_generator import clean_model_prose


def test_keeps_only_revised_version():
    text = "Draft line one.\n\n***\n\n(Revised Version)\n\nBarnaby sighed. \"Indeed.\""
    assert clean_model_prose(text) == "Barnaby sighed. \"Indeed.\""


def test_converts_screenplay_lines_to_prose():
    text = "Reginald (sweating profusely): Nothing to see!\nAgatha: Since when?\nBarnaby: Indeed, my Lord."
    out = clean_model_prose(text).splitlines()
    assert out == ['"Nothing to see!" cried Reginald.', '"Since when?" asked Agatha.', '"Indeed, my Lord," said Barnaby.']


def test_leaves_normal_prose_alone():
    text = 'At noon: lunch. "Rather," said Hugo.\n\nHe left.'
    assert clean_model_prose(text) == text


def test_strips_preamble():
    assert clean_model_prose("Here is the scene:\n\nHugo fell over.") == "Hugo fell over."

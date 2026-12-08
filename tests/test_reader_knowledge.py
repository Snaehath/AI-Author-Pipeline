from story_engine.epistemic.reader_knowledge import ReaderKnowledge


def test_reader_knowledge_reveal_and_round_trip():
    rk = ReaderKnowledge()
    assert not rk.reader_knows("marrow_destroyed")
    rk.reveal_to_reader("marrow_destroyed")
    rk.reveal_to_reader("marrow_destroyed")
    assert rk.reader_knows("marrow_destroyed")
    assert rk.revealed_secrets == ["marrow_destroyed"]
    assert rk.has_dramatic_irony(character_knows=False, fact_id="marrow_destroyed")
    assert not rk.has_dramatic_irony(character_knows=True, fact_id="marrow_destroyed")
    restored = ReaderKnowledge.from_dict(rk.to_dict())
    assert restored.reader_knows("marrow_destroyed")

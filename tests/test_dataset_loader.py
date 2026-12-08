import json

from AI_Author.pipeline.trainer.dataset_loader import load_sft_jsonl_raw, split_chatml_prompt_completion


def test_split_puts_story_only_in_completion():
    record = {"system": "You are a comic novelist.", "instruction": "STORY SO FAR: ...", "input": "",
              "output": "Hugo fell in the pond."}
    pair = split_chatml_prompt_completion(record)
    assert pair["prompt"] == (
        "<|im_start|>system\nYou are a comic novelist.<|im_end|>\n"
        "<|im_start|>user\nSTORY SO FAR: ...<|im_end|>\n"
        "<|im_start|>assistant\n"
    )
    assert pair["completion"] == "Hugo fell in the pond.<|im_end|>"


def test_split_appends_input_to_instruction():
    pair = split_chatml_prompt_completion({"instruction": "Write.", "input": "POV: first person", "output": "x"})
    assert "<|im_start|>user\nWrite.\n\nPOV: first person<|im_end|>" in pair["prompt"]


def test_load_sft_jsonl_raw(tmp_path):
    path = tmp_path / "data.jsonl"
    path.write_text(json.dumps({"instruction": "hi", "output": "hello"}) + "\n\n", encoding="utf-8")
    entries = load_sft_jsonl_raw(path)
    assert entries == [{"instruction": "hi", "output": "hello"}]

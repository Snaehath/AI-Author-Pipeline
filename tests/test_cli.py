import pytest
import yaml

from AI_Author import cli


def test_config_merges_over_defaults(tmp_path):
    cfg_file = tmp_path / "author.yaml"
    cfg_file.write_text(yaml.safe_dump({"writer": {"model": "my-model"}}), encoding="utf-8")
    cfg = cli.load_config(cfg_file)
    assert cfg["writer"]["model"] == "my-model"
    assert cfg["writer"]["backend"] == "ollama"
    assert cfg["planner"]["chapters"] == 6


def test_missing_explicit_config_is_an_error(tmp_path):
    with pytest.raises(SystemExit):
        cli.load_config(tmp_path / "nope.yaml")


def test_shipped_config_is_valid():
    cfg = cli.load_config(cli.DEFAULT_CONFIG)
    assert cfg["writer"]["backend"] in {"ollama", "gguf", "adapter"}
    assert cfg["writer"]["model"]


def test_check_command_exit_codes(tmp_path, capsys):
    good = cli.PROJECT_ROOT / "stories" / "hampshire_marrow.yaml"
    cli.main(["check", str(good)])
    assert "0 error(s)" in capsys.readouterr().out

    bad = tmp_path / "bad.yaml"
    data = yaml.safe_load(good.read_text(encoding="utf-8"))
    data["chapters"][0]["scenes"][0]["characters"].append("Nobody Atall")
    bad.write_text(yaml.safe_dump(data), encoding="utf-8")
    with pytest.raises(SystemExit):
        cli.main(["check", str(bad)])


def test_example_command_writes_a_story(tmp_path):
    out = tmp_path / "example.yaml"
    cli.main(["example", "-o", str(out)])
    assert out.exists()


def test_unknown_backend_is_rejected():
    with pytest.raises(SystemExit):
        cli.make_generator({"backend": "telepathy", "model": "x", "host": "", "n_ctx": 1})

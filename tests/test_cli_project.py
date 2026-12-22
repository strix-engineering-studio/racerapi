from typer.testing import CliRunner

from racerapi.cli.app import app


def test_new_command_creates_a_project_with_supported_contracts(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    runner = CliRunner()

    result = runner.invoke(app, ["new", "demo-api", "--db", "none"])

    assert result.exit_code == 0, result.output
    project = tmp_path / "demo-api"
    assert (project / "main.py").is_file()
    assert (project / "src/demo_api/main.py").is_file()
    assert (project / "src/demo_api/modules/health/api.py").is_file()
    assert "racerapi>=1.0.0,<2.0.0" in (project / "pyproject.toml").read_text()

    monkeypatch.chdir(project)
    generated = runner.invoke(app, ["generate", "module", "products"])
    assert generated.exit_code == 0, generated.output
    assert (project / "src/demo_api/modules/products/api.py").is_file()

import pytest

from main import main


@pytest.fixture
def run(tmp_path):
    """Return a helper that runs the CLI against a temporary data file."""
    data_file = str(tmp_path / "data.json")

    def _run(*args):
        return main(["--data-file", data_file, *args])

    return _run


def test_add_and_list_users(run, capsys):
    assert run("add-user", "--name", "Alex", "--email", "alex@example.com") == 0
    assert run("list-users") == 0
    output = capsys.readouterr().out
    assert "Added user: Alex" in output
    assert "alex@example.com" in output


def test_duplicate_user_is_an_error(run, capsys):
    run("add-user", "--name", "Alex")
    assert run("add-user", "--name", "alex") == 1
    assert "already exists" in capsys.readouterr().err


def test_add_project_requires_existing_user(run, capsys):
    assert run("add-project", "--user", "Nobody", "--title", "CLI Tool") == 1
    assert "not found" in capsys.readouterr().err


def test_invalid_due_date_is_an_error(run, capsys):
    run("add-user", "--name", "Alex")
    code = run("add-project", "--user", "Alex", "--title", "CLI Tool", "--due-date", "tomorrow")
    assert code == 1
    assert "YYYY-MM-DD" in capsys.readouterr().err


def test_full_workflow(run, capsys):
    run("add-user", "--name", "Alex")
    run("add-project", "--user", "Alex", "--title", "CLI Tool", "--description", "Build it")
    run("add-task", "--project", "CLI Tool", "--title", "Implement add-task", "--assigned-to", "Alex")
    assert run("complete-task", "--project", "CLI Tool", "--title", "Implement add-task") == 0
    capsys.readouterr()  # throw away earlier output

    assert run("list-tasks", "--project", "CLI Tool") == 0
    output = capsys.readouterr().out
    assert "Implement add-task" in output
    assert "complete" in output


def test_list_projects_for_one_user(run, capsys):
    run("add-user", "--name", "Alex")
    run("add-user", "--name", "Sam")
    run("add-project", "--user", "Alex", "--title", "Alex Project")
    run("add-project", "--user", "Sam", "--title", "Sam Project")
    capsys.readouterr()

    run("list-projects", "--user", "Alex")
    output = capsys.readouterr().out
    assert "Alex Project" in output
    assert "Sam Project" not in output


def test_search_projects(run, capsys):
    run("add-user", "--name", "Alex")
    run("add-project", "--user", "Alex", "--title", "Website", "--description", "Portfolio site")
    run("add-project", "--user", "Alex", "--title", "CLI Tool")
    capsys.readouterr()

    run("search-projects", "--keyword", "portfolio")
    output = capsys.readouterr().out
    assert "Website" in output
    assert "CLI Tool" not in output


def test_edit_project(run, capsys):
    run("add-user", "--name", "Alex")
    run("add-project", "--user", "Alex", "--title", "CLI Tool")
    assert run("edit-project", "--title", "CLI Tool", "--new-title", "CLI Tool v2") == 0
    assert run("edit-project", "--title", "CLI Tool v2") == 1  # nothing to update
    capsys.readouterr()
    run("list-projects")
    assert "CLI Tool v2" in capsys.readouterr().out


def test_completing_unknown_task_is_an_error(run, capsys):
    run("add-user", "--name", "Alex")
    run("add-project", "--user", "Alex", "--title", "CLI Tool")
    assert run("complete-task", "--project", "CLI Tool", "--title", "Ghost task") == 1
    assert "not found" in capsys.readouterr().err


def test_corrupted_data_file_gives_a_clear_error(tmp_path, capsys):
    data_file = tmp_path / "data.json"
    data_file.write_text("{ broken")
    assert main(["--data-file", str(data_file), "list-users"]) == 1
    assert "not valid JSON" in capsys.readouterr().err


def test_no_command_shows_usage_error(capsys):
    with pytest.raises(SystemExit):
        main([])
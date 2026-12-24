import json

import pytest

from models.project import Project
from models.task import Task
from models.user import User
from utils.storage import StorageError, load_users, save_users


def test_save_then_load_returns_the_same_data(tmp_path):
    filepath = tmp_path / "data.json"
    user = User("Alex", "alex@example.com")
    project = Project("CLI Tool")
    project.add_task(Task("Task one"))
    user.add_project(project)

    save_users([user], filepath)
    loaded = load_users(filepath)

    assert len(loaded) == 1
    assert loaded[0].name == "Alex"
    assert loaded[0].projects[0].tasks[0].title == "Task one"


def test_missing_file_means_no_users(tmp_path):
    assert load_users(tmp_path / "does_not_exist.json") == []


def test_empty_file_means_no_users(tmp_path):
    filepath = tmp_path / "data.json"
    filepath.write_text("")
    assert load_users(filepath) == []


def test_invalid_json_raises_storage_error(tmp_path):
    filepath = tmp_path / "data.json"
    filepath.write_text("{ this is not json")
    with pytest.raises(StorageError):
        load_users(filepath)


def test_wrong_structure_raises_storage_error(tmp_path):
    filepath = tmp_path / "data.json"
    filepath.write_text(json.dumps({"people": []}))
    with pytest.raises(StorageError):
        load_users(filepath)


def test_save_creates_missing_folders(tmp_path):
    filepath = tmp_path / "new_folder" / "data.json"
    save_users([User("Alex")], filepath)
    assert filepath.exists()
    
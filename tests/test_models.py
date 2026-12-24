import pytest

from models.person import Person
from models.project import Project
from models.task import Task
from models.user import User


def test_user_inherits_from_person():
    user = User("Alex", "alex@example.com")
    assert isinstance(user, Person)
    assert user.name == "Alex"
    assert user.email == "alex@example.com"


def test_name_is_stripped_and_cannot_be_empty():
    assert User("  Alex  ").name == "Alex"
    with pytest.raises(ValueError):
        User("   ")


def test_invalid_email_is_rejected():
    with pytest.raises(ValueError):
        User("Alex", "not-an-email")


def test_ids_increase_automatically():
    first = Task("First")
    second = Task("Second")
    assert second.id == first.id + 1


def test_project_due_date_validation():
    assert Project("Site", due_date="2026-12-31").due_date == "2026-12-31"
    assert Project("Site").due_date is None
    with pytest.raises(ValueError):
        Project("Site", due_date="31/12/2026")


def test_task_status_rules():
    task = Task("Write docs")
    assert task.status == "pending"
    task.complete()
    assert task.is_complete
    with pytest.raises(ValueError):
        task.status = "finished"


def test_user_has_many_projects_and_project_has_many_tasks():
    user = User("Alex")
    project = Project("CLI Tool")
    project.add_task(Task("Task one"))
    project.add_task(Task("Task two"))
    user.add_project(project)
    user.add_project(Project("Website"))
    assert len(user.projects) == 2
    assert len(project.tasks) == 2


def test_duplicate_titles_are_rejected():
    user = User("Alex")
    project = Project("CLI Tool")
    user.add_project(project)
    with pytest.raises(ValueError):
        user.add_project(Project("cli tool"))
    project.add_task(Task("Task one"))
    with pytest.raises(ValueError):
        project.add_task(Task("TASK ONE"))


def test_completed_count():
    project = Project("CLI Tool")
    done = Task("Done task")
    done.complete()
    project.add_task(done)
    project.add_task(Task("Open task"))
    assert project.completed_count == 1


def test_user_survives_a_dict_round_trip():
    user = User("Alex", "alex@example.com")
    project = Project("CLI Tool", "A tool", "2026-12-31")
    project.add_task(Task("Task one", assigned_to="Alex"))
    user.add_project(project)

    copy = User.from_dict(user.to_dict())

    assert copy.name == "Alex"
    assert copy.projects[0].title == "CLI Tool"
    assert copy.projects[0].due_date == "2026-12-31"
    assert copy.projects[0].tasks[0].assigned_to == "Alex"
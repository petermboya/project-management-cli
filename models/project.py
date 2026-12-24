"""Project model: belongs to one user and contains many tasks."""

from datetime import datetime

from models.task import Task


class Project:
    """A project with a title, description, optional due date and a list of tasks."""

    # Class attribute shared by every Project: used to hand out unique IDs
    _next_id = 1
    DATE_FORMAT = "%Y-%m-%d"

    def __init__(self, title, description="", due_date=None, project_id=None):
        """Create a project. project_id is only passed in when loading from JSON."""
        self.title = title              # goes through the title setter
        self.description = description
        self.due_date = due_date        # goes through the due_date setter
        self.tasks = []                 # one project -> many tasks

        if project_id is None:
            project_id = Project._next_id
        self.id = project_id
        Project._next_id = max(Project._next_id, project_id + 1)

    @property
    def title(self):
        """Return the project title."""
        return self._title

    @title.setter
    def title(self, value):
        """Set the title, rejecting empty values."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Project title cannot be empty.")
        self._title = value.strip()

    @property
    def due_date(self):
        """Return the due date as 'YYYY-MM-DD', or None if there is none."""
        return self._due_date

    @due_date.setter
    def due_date(self, value):
        """Set the due date. It must use the format YYYY-MM-DD."""
        if not value:
            self._due_date = None
            return
        try:
            datetime.strptime(value, Project.DATE_FORMAT)
        except (ValueError, TypeError):
            raise ValueError("Due date must use the format YYYY-MM-DD, e.g. 2026-12-31.")
        self._due_date = value

    @property
    def completed_count(self):
        """Return how many of the project's tasks are complete."""
        return sum(1 for task in self.tasks if task.is_complete)

    def find_task(self, title):
        """Return the task with this title (ignoring upper/lower case), or None."""
        for task in self.tasks:
            if task.title.lower() == title.strip().lower():
                return task
        return None

    def add_task(self, task):
        """Add a task to this project. Task titles must be unique inside a project."""
        if self.find_task(task.title):
            raise ValueError(f"Project '{self.title}' already has a task called '{task.title}'.")
        self.tasks.append(task)

    def to_dict(self):
        """Convert the project (and its tasks) to a dictionary that can be saved as JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "due_date": self.due_date,
            "tasks": [task.to_dict() for task in self.tasks],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a project (and its tasks) from a dictionary loaded from JSON."""
        project = cls(
            title=data["title"],
            description=data.get("description", ""),
            due_date=data.get("due_date"),
            project_id=data.get("id"),
        )
        for task_data in data.get("tasks", []):
            project.tasks.append(Task.from_dict(task_data))
        return project

    def __str__(self):
        """Readable text for the CLI, e.g. 'CLI Tool (1/3 tasks done)'."""
        return f"{self.title} ({self.completed_count}/{len(self.tasks)} tasks done)"

    def __repr__(self):
        """Developer-friendly text, handy when debugging."""
        return f"Project(id={self.id}, title={self.title!r}, tasks={len(self.tasks)})"
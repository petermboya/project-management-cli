"""Task model: the smallest unit of work inside a project."""


class Task:
    """A single task that belongs to one project."""

    # Class attribute shared by every Task: used to hand out unique IDs
    _next_id = 1
    # The only statuses a task is allowed to have
    STATUSES = ("pending", "complete")

    def __init__(self, title, status="pending", assigned_to=None, task_id=None):
        """Create a task. task_id is only passed in when loading from the JSON file."""
        self.title = title              # goes through the title setter (validation)
        self.status = status            # goes through the status setter (validation)
        self.assigned_to = assigned_to  # name of the user doing the task, or None

        if task_id is None:
            task_id = Task._next_id
        self.id = task_id
        # Keep the counter ahead of every ID we have seen so IDs never repeat
        Task._next_id = max(Task._next_id, task_id + 1)

    @property
    def title(self):
        """Return the task title."""
        return self._title

    @title.setter
    def title(self, value):
        """Set the title, rejecting empty values."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Task title cannot be empty.")
        self._title = value.strip()

    @property
    def status(self):
        """Return the task status ('pending' or 'complete')."""
        return self._status

    @status.setter
    def status(self, value):
        """Set the status, allowing only the values in STATUSES."""
        value = str(value).strip().lower()
        if value not in Task.STATUSES:
            raise ValueError(f"Status must be one of: {', '.join(Task.STATUSES)}.")
        self._status = value

    @property
    def is_complete(self):
        """Return True when the task has been completed."""
        return self._status == "complete"

    def complete(self):
        """Mark the task as complete."""
        self.status = "complete"

    def to_dict(self):
        """Convert the task to a dictionary that can be saved as JSON."""
        return {
            "id": self.id,
            "title": self.title,
            "status": self.status,
            "assigned_to": self.assigned_to,
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a task from a dictionary loaded from JSON."""
        return cls(
            title=data["title"],
            status=data.get("status", "pending"),
            assigned_to=data.get("assigned_to"),
            task_id=data.get("id"),
        )

    def __str__(self):
        """Readable text for the CLI, e.g. '[x] Write tests'."""
        mark = "x" if self.is_complete else " "
        return f"[{mark}] {self.title}"

    def __repr__(self):
        """Developer-friendly text, handy when debugging."""
        return f"Task(id={self.id}, title={self.title!r}, status={self.status!r})"
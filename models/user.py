"""User model: a Person who owns one or more projects."""

from models.person import Person
from models.project import Project


class User(Person):
    """A user of the system. Inherits name and email from Person."""

    # Class attribute shared by every User: used to hand out unique IDs
    _next_id = 1

    def __init__(self, name, email="", user_id=None):
        """Create a user. user_id is only passed in when loading from JSON."""
        super().__init__(name, email)   # Person handles name and email
        self.projects = []              # one user -> many projects

        if user_id is None:
            user_id = User._next_id
        self.id = user_id
        User._next_id = max(User._next_id, user_id + 1)

    def find_project(self, title):
        """Return this user's project with the given title (ignoring case), or None."""
        for project in self.projects:
            if project.title.lower() == title.strip().lower():
                return project
        return None

    def add_project(self, project):
        """Add a project to this user. Titles must be unique for one user."""
        if self.find_project(project.title):
            raise ValueError(f"{self.name} already has a project called '{project.title}'.")
        self.projects.append(project)

    def to_dict(self):
        """Convert the user (and their projects and tasks) to a dictionary for JSON."""
        return {
            "id": self.id,
            "name": self.name,
            "email": self.email,
            "projects": [project.to_dict() for project in self.projects],
        }

    @classmethod
    def from_dict(cls, data):
        """Rebuild a user (and their projects and tasks) from a dictionary loaded from JSON."""
        user = cls(
            name=data["name"],
            email=data.get("email", ""),
            user_id=data.get("id"),
        )
        for project_data in data.get("projects", []):
            user.projects.append(Project.from_dict(project_data))
        return user

    def __str__(self):
        """Readable text for the CLI, e.g. 'Alex <alex@example.com>'."""
        if self.email:
            return f"{self.name} <{self.email}>"
        return self.name

    def __repr__(self):
        """Developer-friendly text, handy when debugging."""
        return f"User(id={self.id}, name={self.name!r}, projects={len(self.projects)})"
"""Turn users, projects and tasks into neat tables using the tabulate package."""

from tabulate import tabulate


def format_users(users):
    """Return a table of users, or a message if there are none."""
    if not users:
        return "No users found."
    rows = [[u.id, u.name, u.email or "-", len(u.projects)] for u in users]
    return tabulate(rows, headers=["ID", "Name", "Email", "Projects"], tablefmt="grid")


def format_projects(pairs):
    """Return a table of projects. pairs is a list of (owner, project) tuples."""
    if not pairs:
        return "No projects found."
    rows = [
        [
            project.id,
            project.title,
            owner.name,
            project.due_date or "-",
            f"{project.completed_count}/{len(project.tasks)}",
        ]
        for owner, project in pairs
    ]
    headers = ["ID", "Title", "Owner", "Due date", "Tasks done"]
    return tabulate(rows, headers=headers, tablefmt="grid")


def format_tasks(project):
    """Return a table of a project's tasks, or a message if it has none."""
    if not project.tasks:
        return f"Project '{project.title}' has no tasks yet."
    rows = [[t.id, t.title, t.status, t.assigned_to or "-"] for t in project.tasks]
    table = tabulate(rows, headers=["ID", "Title", "Status", "Assigned to"], tablefmt="grid")
    return f"Tasks for project '{project.title}':\n{table}"
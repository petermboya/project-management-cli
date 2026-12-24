"""Project Management CLI Tool: entry point.

Run `python main.py --help` to see every command.
"""

import argparse
import sys

from models.project import Project
from models.task import Task
from models.user import User
from utils import display
from utils.helpers import find_project, find_user
from utils.storage import DATA_FILE, StorageError, load_users, save_users


# ---------------------------------------------------------------------------
# Command handlers. Each one receives the parsed arguments and the list of
# users, changes or reads the data, and returns a message to print.
# Problems are reported by raising ValueError; main() prints them nicely.
# ---------------------------------------------------------------------------

def cmd_add_user(args, users):
    """Create a new user."""
    if find_user(users, args.name):
        raise ValueError(f"User '{args.name}' already exists.")
    user = User(args.name, args.email)
    users.append(user)
    return f"Added user: {user}"


def cmd_list_users(args, users):
    """Show all users."""
    return display.format_users(users)


def cmd_add_project(args, users):
    """Add a project to an existing user."""
    user = find_user(users, args.user)
    if not user:
        raise ValueError(f"User '{args.user}' not found. Add them first with add-user.")
    _, existing = find_project(users, args.title)
    if existing:
        raise ValueError(f"A project called '{args.title}' already exists.")
    project = Project(args.title, args.description, args.due_date)
    user.add_project(project)
    return f"Added project '{project.title}' to {user.name}."


def cmd_list_projects(args, users):
    """Show all projects, or only the projects of one user."""
    if args.user:
        user = find_user(users, args.user)
        if not user:
            raise ValueError(f"User '{args.user}' not found.")
        pairs = [(user, project) for project in user.projects]
    else:
        pairs = [(user, project) for user in users for project in user.projects]
    return display.format_projects(pairs)


def cmd_search_projects(args, users):
    """Find projects whose title or description contains a keyword."""
    keyword = args.keyword.lower()
    pairs = [
        (user, project)
        for user in users
        for project in user.projects
        if keyword in project.title.lower() or keyword in project.description.lower()
    ]
    return display.format_projects(pairs)


def cmd_edit_project(args, users):
    """Change a project's title, description or due date."""
    owner, project = find_project(users, args.title)
    if not project:
        raise ValueError(f"Project '{args.title}' not found.")
    if args.new_title is None and args.description is None and args.due_date is None:
        raise ValueError("Nothing to update. Use --new-title, --description or --due-date.")
    if args.new_title is not None:
        _, clash = find_project(users, args.new_title)
        if clash and clash is not project:
            raise ValueError(f"A project called '{args.new_title}' already exists.")
        project.title = args.new_title
    if args.description is not None:
        project.description = args.description
    if args.due_date is not None:
        project.due_date = args.due_date
    return f"Updated project '{project.title}'."


def cmd_add_task(args, users):
    """Add a task to a project, optionally assigning it to a user."""
    _, project = find_project(users, args.project)
    if not project:
        raise ValueError(f"Project '{args.project}' not found.")
    assigned_to = None
    if args.assigned_to:
        assignee = find_user(users, args.assigned_to)
        if not assignee:
            raise ValueError(f"User '{args.assigned_to}' not found.")
        assigned_to = assignee.name
    task = Task(args.title, assigned_to=assigned_to)
    project.add_task(task)
    return f"Added task '{task.title}' to project '{project.title}'."


def cmd_list_tasks(args, users):
    """Show the tasks of one project."""
    _, project = find_project(users, args.project)
    if not project:
        raise ValueError(f"Project '{args.project}' not found.")
    return display.format_tasks(project)


def cmd_complete_task(args, users):
    """Mark a task as complete."""
    _, project = find_project(users, args.project)
    if not project:
        raise ValueError(f"Project '{args.project}' not found.")
    task = project.find_task(args.title)
    if not task:
        raise ValueError(f"Task '{args.title}' not found in project '{project.title}'.")
    if task.is_complete:
        return f"Task '{task.title}' was already complete."
    task.complete()
    return f"Marked task '{task.title}' as complete."


# ---------------------------------------------------------------------------
# argparse setup
# ---------------------------------------------------------------------------

def build_parser():
    """Create the argparse parser with one subcommand per action."""
    parser = argparse.ArgumentParser(
        prog="main.py",
        description="Project Management CLI Tool: manage users, projects and tasks.",
    )
    parser.add_argument(
        "--data-file",
        default=DATA_FILE,
        help="JSON file used to store the data (default: data/data.json)",
    )
    subparsers = parser.add_subparsers(
        dest="command", required=True, title="commands", metavar="<command>"
    )

    # save=True means the data is written back to the file after the command runs
    p = subparsers.add_parser("add-user", help="Create a new user")
    p.add_argument("--name", required=True, help='User name, e.g. "Alex"')
    p.add_argument("--email", default="", help="User email (optional)")
    p.set_defaults(func=cmd_add_user, save=True)

    p = subparsers.add_parser("list-users", help="List all users")
    p.set_defaults(func=cmd_list_users, save=False)

    p = subparsers.add_parser("add-project", help="Add a project to a user")
    p.add_argument("--user", required=True, help="Name of the user who owns the project")
    p.add_argument("--title", required=True, help="Project title")
    p.add_argument("--description", default="", help="Project description (optional)")
    p.add_argument("--due-date", default=None, help="Due date as YYYY-MM-DD (optional)")
    p.set_defaults(func=cmd_add_project, save=True)

    p = subparsers.add_parser("list-projects", help="List projects (optionally for one user)")
    p.add_argument("--user", default=None, help="Only show this user's projects")
    p.set_defaults(func=cmd_list_projects, save=False)

    p = subparsers.add_parser("search-projects", help="Search projects by keyword")
    p.add_argument("--keyword", required=True, help="Text to look for in title or description")
    p.set_defaults(func=cmd_search_projects, save=False)

    p = subparsers.add_parser("edit-project", help="Edit a project's details")
    p.add_argument("--title", required=True, help="Current title of the project")
    p.add_argument("--new-title", default=None, help="New title")
    p.add_argument("--description", default=None, help="New description")
    p.add_argument("--due-date", default=None, help="New due date as YYYY-MM-DD")
    p.set_defaults(func=cmd_edit_project, save=True)

    p = subparsers.add_parser("add-task", help="Add a task to a project")
    p.add_argument("--project", required=True, help="Title of the project")
    p.add_argument("--title", required=True, help="Task title")
    p.add_argument("--assigned-to", default=None, help="Name of the user doing the task")
    p.set_defaults(func=cmd_add_task, save=True)

    p = subparsers.add_parser("list-tasks", help="List the tasks of a project")
    p.add_argument("--project", required=True, help="Title of the project")
    p.set_defaults(func=cmd_list_tasks, save=False)

    p = subparsers.add_parser("complete-task", help="Mark a task as complete")
    p.add_argument("--project", required=True, help="Title of the project")
    p.add_argument("--title", required=True, help="Task title")
    p.set_defaults(func=cmd_complete_task, save=True)

    return parser


def main(argv=None):
    """Run the CLI. Returns 0 on success and 1 on an error."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        users = load_users(args.data_file)
        message = args.func(args, users)
        if args.save:
            save_users(users, args.data_file)
        print(message)
        return 0
    except (ValueError, StorageError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
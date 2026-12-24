# Project Management CLI Tool

A Python command-line application for managing users, projects and tasks for a team of developers. Everything is saved to a local JSON file, so your data is still there the next time you run the tool.

## Features

- Create and list users
- Add projects to specific users, with an optional description and due date
- List all projects, show only one user's projects, or search projects by keyword
- Edit a project's title, description or due date
- Add tasks to projects, assign them to users and mark them as complete
- Save and load all data as JSON, with clear error messages for missing or corrupted files
- Clean tables in the terminal using the `tabulate` package

## Project Structure

```
project-management-cli/
├── main.py              # CLI entry point (argparse commands)
├── models/              # Class definitions
│   ├── person.py        # Person base class
│   ├── user.py          # User (inherits from Person)
│   ├── project.py       # Project
│   └── task.py          # Task
├── utils/               # Helper code
│   ├── storage.py       # Save and load JSON
│   ├── helpers.py       # Find users and projects
│   └── display.py       # Format tables
├── data/
│   └── data.json        # Saved data (sample data included)
├── tests/               # pytest tests
├── screenshots/         # Images used in this README
├── requirements.txt     # Dependencies
├── pytest.ini
└── README.md
```

## Design

- **Classes:** `Person` (base class), `User` (inherits from `Person`), `Project` and `Task`.
- **Relationships:** one user has many projects, and one project has many tasks. A task can be assigned to any user, so a user can work on tasks in many projects and a project can have several contributors.
- **OOP features used:** inheritance, `@property` getters and setters for validation (for example, rejecting empty names or badly formatted dates), class attributes as ID counters, class methods (`from_dict`), and `__str__` / `__repr__` for readable output.
- **Persistence:** users, projects and tasks are saved as nested JSON in `data/data.json`.

## Setup

You need Python 3.10 or newer.

1. Clone the repository:

   ```
   git clone https://github.com/petermboya/project-management-cli.git
   cd project-management-cli
   ```

2. Create and activate a virtual environment:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. Install the dependencies:

   ```
   pip install -r requirements.txt
   ```

## Usage

Run commands from the project root. Use `--help` to see all commands, or add `--help` after a command to see its options.

```
python main.py --help
python main.py add-user --help
```

| Command | What it does |
|---|---|
| `add-user` | Create a new user |
| `list-users` | List all users |
| `add-project` | Add a project to a user |
| `list-projects` | List all projects, or one user's projects with `--user` |
| `search-projects` | Find projects by keyword in the title or description |
| `edit-project` | Change a project's title, description or due date |
| `add-task` | Add a task to a project, optionally assigned to a user |
| `list-tasks` | List the tasks of a project |
| `complete-task` | Mark a task as complete |

### Examples

```
python main.py add-user --name "Alex" --email "alex@example.com"
python main.py add-project --user "Alex" --title "CLI Tool" --description "Build the project tracker" --due-date 2026-12-31
python main.py add-task --project "CLI Tool" --title "Implement add-task" --assigned-to "Alex"
python main.py complete-task --project "CLI Tool" --title "Implement add-task"
python main.py list-projects --user "Alex"
python main.py list-tasks --project "CLI Tool"
python main.py search-projects --keyword "tracker"
python main.py edit-project --title "CLI Tool" --due-date 2027-01-15
```

Due dates use the format `YYYY-MM-DD`. If something goes wrong (for example, an unknown user or an invalid date), the tool prints a clear `Error: ...` message instead of crashing.

![CLI output](screenshots/screenshot2.png)
![Passing tests](screenshots/screenshot.png)

## Data Storage

All data is stored in `data/data.json`. The repository includes sample data. To start fresh, delete the file and it will be created again the next time you add something. If the file is damaged, the tool reports it and does not overwrite it. You can use another file with `--data-file`, for example `python main.py --data-file my_data.json list-users`.

## Running the Tests

```
pytest -v
```

The tests cover the models, JSON storage (including missing and corrupted files) and the CLI commands. They use temporary files, so your real data is never touched.

![Passing tests](screenshot.png)
![Table example when data is added] (screenshots)


## Debugging Tips

- Run `pytest -v` to see which test fails and why.
- Use `--data-file` with a scratch file to try commands without changing your real data.
- Error messages say exactly what went wrong, such as which user or project was not found.

## Known Issues

- Project titles must be unique across all users, because commands find projects by title.
- There are no delete commands or a way to rename a user yet.
- The data file is not locked, so running two commands at exactly the same time could overwrite each other's changes.

## Author

Peter Mboya ([petermboya](https://github.com/petermboya))
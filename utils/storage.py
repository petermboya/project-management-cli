"""Saving and loading users (with their projects and tasks) as a JSON file."""

import json
import os

from models.user import User

# data/data.json, next to the models/ and utils/ folders
DATA_FILE = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "data.json"
)


class StorageError(Exception):
    """Raised when the data file cannot be read or written."""


def load_users(filepath=DATA_FILE):
    """Load all users from the JSON file. A missing or empty file means no users yet."""
    if not os.path.exists(filepath) or os.path.getsize(filepath) == 0:
        return []
    try:
        with open(filepath, "r") as file:
            data = json.load(file)
        return [User.from_dict(item) for item in data["users"]]
    except json.JSONDecodeError as error:
        # Must come before the ValueError handler: JSONDecodeError is a kind of ValueError
        raise StorageError(f"{filepath} is not valid JSON ({error}).") from error
    except (KeyError, TypeError, ValueError, AttributeError) as error:
        raise StorageError(f"{filepath} has an unexpected structure ({error!r}).") from error
    except OSError as error:
        raise StorageError(f"Could not read {filepath}: {error}") from error


def save_users(users, filepath=DATA_FILE):
    """Write all users (and their projects and tasks) to the JSON file."""
    try:
        folder = os.path.dirname(filepath)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(filepath, "w") as file:
            json.dump({"users": [user.to_dict() for user in users]}, file, indent=2)
    except OSError as error:
        raise StorageError(f"Could not write {filepath}: {error}") from error
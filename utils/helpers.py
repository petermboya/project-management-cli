"""Small helper functions for looking things up across all users."""


def find_user(users, name):
    """Return the user with this name (ignoring upper/lower case), or None."""
    for user in users:
        if user.name.lower() == name.strip().lower():
            return user
    return None


def find_project(users, title):
    """Search every user's projects. Return (owner, project), or (None, None) if not found."""
    for user in users:
        project = user.find_project(title)
        if project:
            return user, project
    return None, None
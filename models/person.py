"""Person model: the base class that User inherits from."""


class Person:
    """Base class holding the details every person in the system has."""

    def __init__(self, name, email=""):
        """Create a person. The values go through the setters below, so they are validated."""
        self.name = name
        self.email = email

    @property
    def name(self):
        """Return the person's name."""
        return self._name

    @name.setter
    def name(self, value):
        """Set the name, rejecting empty values and removing extra spaces."""
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Name cannot be empty.")
        self._name = value.strip()

    @property
    def email(self):
        """Return the person's email (an empty string if none was given)."""
        return self._email

    @email.setter
    def email(self, value):
        """Set the email. It is optional, but if given it must contain an '@'."""
        value = (value or "").strip()
        if value and "@" not in value:
            raise ValueError(f"'{value}' is not a valid email address.")
        self._email = value

    def __str__(self):
        """Readable text used when the person is printed."""
        return self.name
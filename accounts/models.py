from django.contrib.auth.models import AbstractUser


class User(AbstractUser):
    """A person with an account. Same as Django's default user for now."""

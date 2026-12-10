"""Settings for running tests: SQLite and a dummy secret key by default.

CI overrides these values with environment variables to test on PostgreSQL.
"""
import os

os.environ.setdefault('SECRET_KEY', 'test-secret-key')
os.environ.setdefault('USE_SQLITE', 'True')

from .settings import *  # noqa: E402,F401,F403

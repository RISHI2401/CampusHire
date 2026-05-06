import sqlite3
from flask import g

DATABASE = 'campushire.db'

def get_db():
    """Establish and return a connection to the SQLite database."""
    # Try to get the connection from the Flask global object
    db = getattr(g, '_database', None)
    if db is None:
        # Create a new connection if one doesn't exist for this app context
        db = g._database = sqlite3.connect(DATABASE)
        # Configure connection to return row objects that behave like dicts (columns accessible by name)
        db.row_factory = sqlite3.Row
    return db

def close_connection(exception):
    """Close the database connection at the end of the request.
    This function will be registered to run automatically by Flask."""
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

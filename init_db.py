import sqlite3
from werkzeug.security import generate_password_hash

DATABASE = 'campushire.db'
SCHEMA_FILE = 'schema.sql'

def init_db():
    """Initialize the database by executing the schema.sql script."""
    print(f"Connecting to database '{DATABASE}'...")
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    
    try:
        print(f"Reading schema from '{SCHEMA_FILE}'...")
        with open(SCHEMA_FILE, 'r') as f:
            schema_script = f.read()
            
        print("Executing schema script...")
        # executescript allows running multiple SQL commands at once
        cursor.executescript(schema_script)
        
        print("Seeding default admin user...")
        # Hash password securely
        admin_password = generate_password_hash("admin123")
        try:
            cursor.execute(
                "INSERT INTO users (username, password, role, status) VALUES (?, ?, 'admin', 'active')",
                ('admin', admin_password)
            )
            print("Default admin created (username: admin, password: admin123).")
        except sqlite3.IntegrityError:
            # UNIQUE constraint prevents duplicate admin on repeated script runs
            print("Admin user already exists.")
            
        # Commit the transaction
        conn.commit()
        print("Database initialized successfully.")
        
    except FileNotFoundError:
        print(f"Error: Schema file '{SCHEMA_FILE}' not found.")
        print("Please ensure it is located in the same directory.")
    except sqlite3.Error as e:
        print(f"An SQLite error occurred: {e}")
    finally:
        # Always make sure to close the connection
        conn.close()

if __name__ == '__main__':
    init_db()

# CampusHire Portal

CampusHire Portal is a simple role-based web application built to help universities manage their placement process. It connects students looking for jobs with companies posting placement drives, and includes an admin panel to oversee and verify everything.

## Tech Stack
* Python (Flask)
* SQLite
* HTML / CSS & Bootstrap
* Jinja2

## Setup Instructions

1. **Create and activate a virtual environment:**
   ```bash
   python -m venv venv
   venv\Scripts\activate   # For Windows
   ```

2. **Install dependencies:**
   ```bash
   pip install flask werkzeug
   ```

3. **Initialize the Database:**
   This will create `campushire.db`, apply the schema, and automatically insert a default `admin` account.
   ```bash
   python init_db.py
   ```

4. **Run the Project:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your web browser. 

*Note: Default admin credentials are `admin` / `admin123`.*

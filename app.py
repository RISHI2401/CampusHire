from flask import Flask
import db

# Import our registered route blueprints mapped to the new folder
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.company import company_bp
from routes.student import student_bp

app = Flask(__name__)
# Secret key is required to use sessions and flash messages
app.secret_key = 'dev-secret-key'
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Register the database teardown function so it closes correctly
app.teardown_appcontext(db.close_connection)

# Register the Blueprints with the main application
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(company_bp)
app.register_blueprint(student_bp)

if __name__ == '__main__':
    # Run the Flask development server on port 5000
    app.run(debug=True)
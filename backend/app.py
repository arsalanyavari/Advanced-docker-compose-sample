from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
import os


app = Flask(__name__)

# Database configuration (Postgres)
def _read_secret(path: str) -> str:
    try:
        with open(path, 'r', encoding='utf-8') as f:
            return f.read().strip()
    except Exception:
        return ""

database_url = os.getenv('DATABASE_URL', '').strip()
if not database_url:
    postgres_user = os.getenv('POSTGRES_USER', 'postgres')
    postgres_db = os.getenv('POSTGRES_DB', 'postgres')
    postgres_host = os.getenv('POSTGRES_HOST', 'db')
    postgres_password = os.getenv('POSTGRES_PASSWORD', '').strip()
    if not postgres_password:
        password_file = os.getenv('POSTGRES_PASSWORD_FILE', '/run/secrets/postgres_password')
        postgres_password = _read_secret(password_file)
    if postgres_password:
        database_url = f"postgresql://{postgres_user}:{postgres_password}@{postgres_host}:5432/{postgres_db}"
    else:
        # Fallback to unauthenticated local connection (for some dev setups)
        database_url = f"postgresql://{postgres_user}@{postgres_host}:5432/{postgres_db}"

app.config['SQLALCHEMY_DATABASE_URI'] = database_url
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# User model for the 'users' table
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False, unique=True)

    def __repr__(self):
        return f"<User {self.name}>"

# Function to create tables manually
def create_tables():
    with app.app_context():  # Ensure app context is available
        db.create_all()

# Call the function to create tables on app startup
create_tables()

# Health endpoint for container orchestration
@app.route('/health', methods=['GET'])
def health():
    try:
        # Simple DB check
        db.session.execute(text('SELECT 1'))
        return jsonify({"status": "ok"}), 200
    except Exception:
        return jsonify({"status": "degraded"}), 503

# GET endpoint to retrieve users
@app.route('/api/users', methods=['GET'])
def get_users():
    users = User.query.all()
    return jsonify([{"id": user.id, "name": user.name, "email": user.email} for user in users])

# Simple root API message for frontend
@app.route('/api/', methods=['GET'])
def api_root():
    return jsonify({"message": "API is reachable"})

# POST endpoint to create a new user
@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json()
    if not data or 'name' not in data or 'email' not in data:
        return jsonify({"error": "Invalid data"}), 400

    # Create a new user and add to the DB
    new_user = User(name=data['name'], email=data['email'])
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"id": new_user.id, "name": new_user.name, "email": new_user.email}), 201

# GET endpoint to retrieve a specific user by ID
@app.route('/api/users/<int:user_id>', methods=['GET'])
def get_user(user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"id": user.id, "name": user.name, "email": user.email})

# DELETE endpoint to delete a user
@app.route('/api/users/<int:user_id>', methods=['DELETE'])
def delete_user(user_id):
    user = User.query.get(user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    db.session.delete(user)
    db.session.commit()
    return jsonify({"message": "User deleted"}), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)


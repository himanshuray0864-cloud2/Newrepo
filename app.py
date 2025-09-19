from flask import Flask, request, jsonify, render_template_string
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
# simple file-based DB for development
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///app.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# simple model
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(128), nullable=False)

    def to_dict(self):
        return {'id': self.id, 'name': self.name}

# home page
@app.route('/')
def index():
    users = User.query.all()
    # tiny inline template so no extra files are needed
    return render_template_string("""
      <h1>Flask API</h1>
      <p>Go to <a href="/api/users">/api/users</a></p>
      <ul>{% for u in users %}<li>{{u.name}}</li>{% else %}<li>No users</li>{% endfor %}</ul>
    """, users=users)

# REST API: list users
@app.route('/api/users', methods=['GET'])
def get_users():
    return jsonify([u.to_dict() for u in User.query.all()])

# REST API: create user
@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.get_json() or {}
    name = data.get('name')
    if not name:
        return jsonify({'error': 'name is required'}), 400
    u = User(name=name)
    db.session.add(u)
    db.session.commit()
    return jsonify(u.to_dict()), 201

# health check (useful later for load balancers)
@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    # ensure tables exist on first run (simple for dev)
    with app.app_context():
        db.create_all()
    app.run(host='0.0.0.0', port=5000, debug=True)

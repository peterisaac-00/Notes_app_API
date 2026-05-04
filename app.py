from flask import Flask, jsonify, request
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from models import db, User, Note
from flask_jwt_extended import create_access_token
from flask_jwt_extended import jwt_required , get_jwt_identity  

app = Flask(__name__)
app.config['SECRET_KEY'] = 'mysecretkey'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///notes.db'
app.config['JWT_SECRET_KEY'] = 'jwtsecretkey'

db.init_app(app)
bcrypt = Bcrypt(app)
jwt = JWTManager(app)

# ------------------ Register ----------
@app.route ('/api/register', methods = ['POST'])    
def register():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password') 

    if User.query.filter_by(username=username).first():
        return jsonify({'Error': 'Username already exists'}), 400

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    
    user = User(username=username, password=hashed_password)
    db.session.add(user)
    db.session.commit()

    return jsonify({'message': 'Account created!'}),200

# ------------------ Login  ----------------
@app.route('/api/login', methods=['POST'])
def login():
    data =request.get_json()
    username = data.get('username')
    password = data.get('password')

    user =User.query.filter_by(username=username).first()
    
    if not user or not bcrypt.check_password_hash(user.password, password):
        return jsonify({'Error': 'Invalid credentials'}),401

    token = create_access_token(identity=str(user.id))
    return jsonify({'token':token}),200

# ------------------ CRUD---------------
@app.route('/api/notes', methods=['GET'])
@jwt_required()  
def get_notes():
    user_id = get_jwt_identity() 
    notes = Note.query.filter_by(user_id=user_id).all()
    
    return jsonify([{
        "id": note.id,
        "title": note.title,
        "content": note.content
    } for note in notes]), 200
 # ------------------ create note  -------------
@app.route('/api/notes', methods=['POST'])
@jwt_required()
def create_note():
    user_id = get_jwt_identity()
    data = request.get_json()
    
    note = Note(title=data['title'], content=data['content'], user_id=user_id)
    db.session.add(note)
    db.session.commit()
    
    return jsonify({"message": "Note created!"}), 201
 # ------------------ Update note ------------------
@app.route('/api/notes/<int:note_id>', methods=['PUT'])
@jwt_required()
def update_note(note_id):
    user_id = get_jwt_identity()
    note = Note.query.get_or_404(note_id)
    
    if str(note.user_id) != user_id:
        return jsonify({"error": "Not allowed!"}), 403
    
    data = request.get_json()
    note.title = data['title']
    note.content = data['content']
    db.session.commit()
    
    return jsonify({"message": "Note updated!"}), 200
# ------------------ Delete note ------------------
@app.route('/api/notes/<int:note_id>', methods=['DELETE'])
@jwt_required()
def delete_note(note_id):
    user_id = get_jwt_identity()
    note = Note.query.get_or_404(note_id)
    
    if str(note.user_id) != user_id:
        return jsonify({"error": "Not allowed!"}), 403
    
    db.session.delete(note)
    db.session.commit()
    
    return jsonify({"message": "Note deleted!"}), 200


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)



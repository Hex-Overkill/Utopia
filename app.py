from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_socketio import SocketIO, emit, join_room
from cryptography.fernet import Fernet
from datetime import datetime
import random

app = Flask(__name__)

app.config['SECRET_KEY'] = 'blacknode'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///chat.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

socketio = SocketIO(app)
DB = SQLAlchemy(app)

# =========================
# DATABASE
# =========================

class Message(DB.Model):
    id = DB.Column(DB.Integer, primary_key=True)
    username = DB.Column(DB.String(50))
    room = DB.Column(DB.String(100))
    encrypted_message = DB.Column(DB.Text)
    timestamp = DB.Column(DB.DateTime, default=datetime.utcnow)

# =========================
# ENCRYPTION
# =========================

key = Fernet.generate_key()
fernet = Fernet(key)

# =========================
# RANDOM HACKER NAMES
# =========================

hacker_names = [
    "ShadowRoot",
    "GhostByte",
    "DarkNode",
    "NullTrace",
    "CipherX",
    "ZeroCool",
    "Phantom",
    "BlackHat",
    "CyberWolf",
    "RootAccess"
]

# =========================
# ROUTES
# =========================

@app.route('/')
def index():
    return render_template('index.html')

# =========================
# SOCKET EVENTS
# =========================

@socketio.on('join_room')
def handle_join(data):

    room = data['room']

    username = data.get('username')

    if not username or username.strip() == "":
        username = random.choice(hacker_names) + str(random.randint(100,999))

    join_room(room)

    # SEND OLD MESSAGES
    old_messages = Message.query.filter_by(room=room).order_by(Message.id.asc()).all()

    for msg in old_messages:

        decrypted = fernet.decrypt(msg.encrypted_message.encode()).decode()

        emit('receive_message', {
            'username': msg.username,
            'message': decrypted,
            'time': msg.timestamp.strftime('%H:%M')
        })

    # SYSTEM MESSAGE
    emit('receive_message', {
        'username': 'SYSTEM',
        'message': f'{username} joined room [{room}]',
        'time': datetime.now().strftime('%H:%M')
    }, room=room)

    # SEND GENERATED NAME BACK
    emit('assigned_name', {
        'username': username
    })


@socketio.on('send_message')
def handle_message(data):

    room = data['room']
    username = data['username']
    message = data['message']

    encrypted = fernet.encrypt(message.encode()).decode()

    msg = Message(
        username=username,
        room=room,
        encrypted_message=encrypted
    )

    DB.session.add(msg)
    DB.session.commit()

    emit('receive_message', {
        'username': username,
        'message': message,
        'time': datetime.now().strftime('%H:%M')
    }, room=room)

# =========================
# START
# =========================

if __name__ == '__main__':

    with app.app_context():
        DB.create_all()

    socketio.run(app, host='0.0.0.0', port=5000, debug=True)
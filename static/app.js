const socket = io();

let currentRoom = '';
let currentUsername = '';

function joinRoom() {

    const room = document.getElementById('room').value;
    let username = document.getElementById('username').value;

    if (!room) {
        alert('Enter room name');
        return;
    }

    currentRoom = room;

    document.getElementById('messages').innerHTML = '';

    socket.emit('join_room', {
        username,
        room
    });
}

function sendMessage() {

    const message = document.getElementById('message').value;

    if (!message.trim()) {
        return;
    }

    socket.emit('send_message', {
        username: currentUsername,
        room: currentRoom,
        message
    });

    document.getElementById('message').value = '';
}

socket.on('assigned_name', data => {

    currentUsername = data.username;

    document.getElementById('username').value = currentUsername;
});

socket.on('receive_message', data => {

    const container = document.getElementById('messages');

    container.innerHTML += `
        <div class="message">
            <div>
                <strong style="color:#00ff99;">
                    ${data.username}
                </strong>

                <small style="color:gray;">
                    [${data.time}]
                </small>
            </div>

            <div>
                ${data.message}
            </div>
        </div>
    `;

    container.scrollTop = container.scrollHeight;
});

document.addEventListener('DOMContentLoaded', () => {

    document.getElementById('message')
    .addEventListener('keypress', function(e) {

        if (e.key === 'Enter') {
            sendMessage();
        }

    });

});

function generateRoomID() {

    const chars =
        'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';

    let room = 'NODE-';

    for (let i = 0; i < 6; i++) {

        room += chars.charAt(
            Math.floor(Math.random() * chars.length)
        );
    }

    return room;
}

function createRoom() {

    const newRoom = generateRoomID();

    document.getElementById('room').value = newRoom;

    joinRoom();
}

function copyRoom() {

    navigator.clipboard.writeText(currentRoom);

    alert('Room copied!');
}

function joinRoom() {

    const room = document.getElementById('room').value;
    let username = document.getElementById('username').value;

    if (!room) {
        alert('Enter room name');
        return;
    }

    currentRoom = room;

    document.getElementById('roomDisplay')
        .innerText = currentRoom;

    document.getElementById('messages')
        .innerHTML = '';

    socket.emit('join_room', {
        username,
        room
    });
}
from flask import Flask, render_template, request, redirect, url_for, session
from flask_socketio import join_room, leave_room, send, SocketIO
from flask_sqlalchemy import SQLAlchemy
import uuid
import os 

import random 
from string import ascii_uppercase

socketio = SocketIO()
db = SQLAlchemy() 
rooms = {}

def generate_unique_code():
    return str(uuid.uuid4())[:4].upper()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'mysecretkey')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///chat.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False
    db.init_app(app)
    socketio.init_app(app)
    
    @app.route("/", methods=["POST", "GET"])
    def home():
        session.clear()
        if request.method == "POST":
            name = request.form.get('name')
            code = request.form.get("code")
            join = request.form.get('join', False)
            create = request.form.get('create', False)
            
            if not name:
                return render_template("home.html", error="Name is required.", name=name, code=code)
            
            if join != False and not code:
                return render_template("home.html", error="Room code required.", name=name, code=code)
            
            room = code
            if create != False:
                room = generate_unique_code()
                rooms[room] = {"members": 0, "messages": []}
                new_room=Room(code=room)
                db.session.add(new_room)
                db.session.commit()
            elif code not in rooms:
                return render_template("home.html", error="Room does not exist.", name=name, code=code)
            
            session["room"] = room
            session["name"] = name
            return redirect(url_for("room"))
            
        return render_template("home.html")
    
    @app.route("/room")
    def room():
        room=session.get("room")
        if room is None or session.get("name") is None or room not in rooms:
            return redirect(url_for("home"))
        return render_template("room.html", code=room,  messages=rooms[room]["messages"])

    @socketio.on("message")
    def message(data):
        room=session.get("room")
        if room not in rooms:
            return
        content={
        "name":session.get("name"),
        "message":data["data"]
        }
        
        send(content , to=room)
        rooms[room]["messages"].append(content)
        new_message=Message(
            room_code=room,
            name=session.get("name"),
            message=data["data"]
        )
        db.session.add(new_message)
        db.session.commit()
        
        print(f"{session.get('name') } said:{data['data']}")

   
    @socketio.on("connect")
    def connect(auth):
        room=session.get("room")
        name=session.get("name")
        if not room or not name:
             return
        if  room not in rooms:
          leave_room(room)
          return
        join_room(room)
        send({"name":name, "message":"has entered the room"}, to=room)
        rooms[room]["members"] +=1
        print(f"{name} has joined room {room}")
       
    @socketio.on("disconnect")
    def disconnect():
        room=session.get("room")
        name=session.get("name")
        leave_room(room)
        if room in rooms:
            rooms[room]["members"]-=1
            if rooms[room]['members']<=0:
                del rooms[room]
        send({"name":name, "message":"has left the room"}, to=room)
        print(f"{name} has left the room {room}")
    
        
           
    
    
    
    return app
from app.models import Room, Message
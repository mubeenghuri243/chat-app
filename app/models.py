from app import db
from datetime import datetime

class Room(db.Model):
    id=db.Column(db.Integer , primary_key=True)
    code=db.Column(db.String(4), unique=True , nullable=False)
    created_at=db.Column(db.DateTime, default=datetime.utcnow)
    
class Message(db.Model):
    id=db.Column(db.Integer , primary_key=True)
    room_code=db.Column(db.String(4), nullable=False)
    name=db.Column(db.String(100) , nullable=False)
    message=db.Column(db.Text, nullable=False)
    timestamp=db.Column(db.DateTime, default=datetime.utcnow)
    
    

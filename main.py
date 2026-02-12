from app import create_app ,db ,socketio
from app.models import Room, Message
import os 

app=create_app()

with app.app_context():
     db.create_all()
     
if __name__ == "__main__":
     port = int(os.environ.get('PORT', 5000))
     print(f"Server starting on port {port}...")
     socketio.run(app, debug=True, host='0.0.0.0', port=port)
    
    
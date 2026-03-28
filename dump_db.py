import json
from app import app, User

def view_db():
    with app.app_context():
        users = User.query.all()
        
        print("\n" + "="*40)
        print("DATABASE CONTENTS")
        print("="*40)
        
        if not users:
            print("Database is currently empty!")
            
        for user in users:
            print(f"\n[User ID: {user.id}]")
            print(f"Parent Email: {user.email}")
            print(f"App Password: {'*' * (len(user.app_password)-4) + user.app_password[-4:]}") # Hide most of it
            
            print("Alias Mapping (JSON):")
            try:
                mapping = json.loads(user.mapping_json)
                print(json.dumps(mapping, indent=2))
            except json.JSONDecodeError:
                print(user.mapping_json)
            print("-" * 40)
        print("\n")

if __name__ == "__main__":
    view_db()

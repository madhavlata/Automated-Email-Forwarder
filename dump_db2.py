import sqlite3
import json
import os

def view_db():
    db_path = os.path.join('instance', 'database.db')
    if not os.path.exists(db_path):
        db_path = 'database.db' # Fallback
        
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id, email, app_password, mapping_json FROM user")
        rows = cursor.fetchall()
        
        with open('db_dump.txt', 'w') as f:
            f.write("=== DATABASE CONTENTS ===\n")
            if not rows:
                f.write("Database is currently empty!\n")
                
            for row in rows:
                user_id, email, password, mapping_str = row
                f.write(f"\n[User ID: {user_id}]\n")
                f.write(f"Parent Email: {email}\n")
                f.write(f"App Password: {'*' * (len(password)-4) + password[-4:]}\n")
                
                f.write("Mapping:\n")
                try:
                    mapping = json.loads(mapping_str)
                    f.write(json.dumps(mapping, indent=2) + "\n")
                except json.JSONDecodeError:
                    f.write(mapping_str + "\n")
                f.write("-" * 50 + "\n")
            
    except sqlite3.OperationalError as e:
        with open('db_dump.txt', 'w') as f:
            f.write(f"Error reading DB: {e}\n")
    finally:
        conn.close()

if __name__ == "__main__":
    view_db()

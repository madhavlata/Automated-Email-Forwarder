import os
import json
from flask import Flask, request, render_template, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from apscheduler.schedulers.background import BackgroundScheduler
import atexit
import logging
from datetime import datetime
from email_utils import process_emails_for_user

app = Flask(__name__)
app.config['SECRET_KEY'] = 'super-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    app_password = db.Column(db.String(150), nullable=False)
    # Mapping JSON string like {"a+1@gmail.com": "b@gmail.com"}
    mapping_json = db.Column(db.Text, nullable=False, default="{}")
    
    def __repr__(self):
        return f'<User {self.email}>'

class Log(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.now)
    status = db.Column(db.String(50))
    message = db.Column(db.Text)
    user = db.relationship('User', backref=db.backref('logs', lazy=True, cascade='all, delete-orphan'))

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    users = User.query.all()
    logs = Log.query.order_by(Log.timestamp.desc()).limit(50).all()
    return render_template('index.html', users=users, logs=logs)

@app.route('/add_user', methods=['POST'])
def add_user():
    email = request.form.get('email')
    app_password = request.form.get('app_password')
    mapping_str = request.form.get('mapping_json')
    
    try:
        # validate json
        json.loads(mapping_str)
    except json.JSONDecodeError:
        flash('Invalid JSON for mapping!')
        return redirect(url_for('index'))
    
    existing_user = User.query.filter_by(email=email).first()
    if existing_user:
        existing_user.app_password = app_password
        existing_user.mapping_json = mapping_str
        flash(f'Updated user {email}!')
    else:
        new_user = User(email=email, app_password=app_password, mapping_json=mapping_str)
        db.session.add(new_user)
        flash(f'Added user {email}!')
        
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/delete_user/<int:user_id>')
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('User deleted!')
    return redirect(url_for('index'))

def run_email_forwarder():
    with app.app_context():
        users = User.query.all()
        for user in users:
            try:
                run_logs = process_emails_for_user(user.email, user.app_password, user.mapping_json)
                if run_logs:
                    for status, msg in run_logs:
                        new_log = Log(user_id=user.id, status=status, message=msg)
                        db.session.add(new_log)
                    db.session.commit()
            except Exception as e:
                logging.error(f"Scheduler error processing {user.email}: {e}")

scheduler = BackgroundScheduler()
# Check emails every 60 seconds
scheduler.add_job(func=run_email_forwarder, trigger="interval", seconds=60)
scheduler.start()
atexit.register(lambda: scheduler.shutdown())

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000, use_reloader=False)

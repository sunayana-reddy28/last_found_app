from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///lost_and_found.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Item Model
class Item(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    item_type = db.Column(db.String(100), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(200), nullable=False)
    date = db.Column(db.DateTime, nullable=False)
    status = db.Column(db.String(50), nullable=False)  # 'lost' or 'found'
    contact = db.Column(db.String(200), nullable=False)
    date_posted = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Item {self.name}>'

# Create database tables
with app.app_context():
    db.create_all()

# Routes
@app.route('/')
def index():
    lost_items = Item.query.filter_by(status='lost').order_by(Item.date_posted.desc()).limit(3).all()
    found_items = Item.query.filter_by(status='found').order_by(Item.date_posted.desc()).limit(3).all()
    return render_template('index.html', lost_items=lost_items, found_items=found_items)

@app.route('/report', methods=['GET', 'POST'])
def report():
    if request.method == 'POST':
        item_type = request.form['itemType']
        name = request.form['itemName']
        description = request.form['description']
        location = request.form['location']
        date = datetime.strptime(request.form['date'], '%Y-%m-%d')
        status = request.form['status']
        contact = request.form['contact']
        
        new_item = Item(
            item_type=item_type,
            name=name,
            description=description,
            location=location,
            date=date,
            status=status,
            contact=contact
        )
        
        db.session.add(new_item)
        db.session.commit()
        
        flash('Your report has been submitted successfully!', 'success')
        return redirect(url_for('index'))
    
    return render_template('report.html')

@app.route('/lost')
def lost_items():
    items = Item.query.filter_by(status='lost').order_by(Item.date_posted.desc()).all()
    return render_template('items.html', items=items, title='Lost Items')

@app.route('/found')
def found_items():
    items = Item.query.filter_by(status='found').order_by(Item.date_posted.desc()).all()
    return render_template('items.html', items=items, title='Found Items')

@app.route('/item/<int:item_id>')
def item_detail(item_id):
    item = Item.query.get_or_404(item_id)
    return render_template('item_detail.html', item=item)

if __name__ == '__main__':
    app.run(debug=True)
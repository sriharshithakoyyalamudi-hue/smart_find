from flask import Flask, render_template , request,redirect, url_for
from models import db , Item, User
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import os
from datetime import datetime
from flask_login import LoginManager, login_required, current_user

from auth import auth_bp

app = Flask(__name__)

import os

app.config['UPLOAD_FOLDER'] = os.path.join(
    app.root_path, 'static', 'uploads'
)

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
app.secret_key = "smartfind-development-secret"
login_manager = LoginManager()
login_manager.init_app(app)

login_manager.login_view = "auth.login"
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Database configuration
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///smartfind.db"

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

# Connect database to Flask
db.init_app(app)
app.register_blueprint(auth_bp)

# Homepage
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/about")
def about():
    return "Welcome to Smart Find - AI Powered Lost and Found System"

from flask import request

@app.route('/find-item', methods=['GET', 'POST'])
@login_required
def find_item():

    if request.method == 'POST':

        item_date = request.form.get('item_date')

        if not item_date:
            return "Please select item date"

        item_date = datetime.strptime(
            item_date, "%Y-%m-%d"
        ).date()

        new_item = Item(
            user_id=current_user.id,
            item_name=request.form['item_name'].strip(),
            description=request.form['description'].strip(),
            category=request.form['category'].strip(),
            item_type='lost',
            location=request.form['location_lost'].strip(),
            item_date=item_date,
            status='pending'
        )

        db.session.add(new_item)
        db.session.commit()

        return redirect(url_for('matches'))

    return render_template('find-item.html')
@app.route('/found-item', methods=['GET', 'POST'])
@login_required
def found_item():

    if request.method == 'POST':

        item_date = request.form.get('item_date')

        if not item_date:
            return "Please select an item date"

        item_date = datetime.strptime(
            item_date, "%Y-%m-%d"
        ).date()

        image = request.files.get('image')
        image_filename = None

        if image and image.filename:
            image_filename = image.filename
            image.save(os.path.join(
                app.config['UPLOAD_FOLDER'],
                image_filename
            ))

        new_item = Item(
            user_id=current_user.id,
            item_name=request.form['item_name'],
            description=request.form['description'],
            category=request.form['category'],
            item_type='found',
            location=request.form['location_found'],
            item_date=item_date,
            image_filename=image_filename,
            status='pending'
        )

        db.session.add(new_item)
        db.session.commit()

        # Get lost items from database
        lost_items = Item.query.filter_by(
            item_type='lost'
        ).all()

        # Find matching items
        matching_items = find_matches(
            lost_items,
            [new_item]
        )

        # Display matching results
        return render_template(
            'match-result.html',
            matches=matching_items
        )

    return render_template('found-item.html')
@app.route('/matches')
@login_required
def matches():
    lost_items = Item.query.filter_by(
        item_type="lost"
    ).all()

    found_items = Item.query.filter_by(
        item_type="found"
    ).all()

    matching_items = find_matches(
        lost_items,
        found_items
    )
    return render_template(
        'matches.html',
        matches=matching_items
    )
# Create database tables
with app.app_context():

    db.create_all()

    print("Smart Find database created successfully!")

def find_matches(lost_items, found_items):

    matches = []

    for lost in lost_items:
        for found in found_items:

            # Compare categories
            if (
                lost.category.lower() !=
                found.category.lower()
            ):
                continue

            # Combine item details
            lost_text = (
                lost.item_name + " " +
                lost.description
            ).lower()

            found_text = (
                found.item_name + " " +
                found.description
            ).lower()

            # Calculate similarity
            documents = [lost_text, found_text]

            vectorizer = TfidfVectorizer()

            tfidf_matrix = vectorizer.fit_transform(
                documents
            )

            similarity = cosine_similarity(
                tfidf_matrix[0:1],
                tfidf_matrix[1:2]
            )[0][0]

            percentage = round(
                similarity * 100, 2
            )

            # Store matching items
            if percentage >= 20:

                matches.append({
                    "lost": lost,
                    "found": found,
                    "similarity": percentage
                })

    return sorted(
        matches,
        key=lambda x: x["similarity"],
        reverse=True
    )
# Run application
if __name__ == "__main__":

    app.run(debug=True)
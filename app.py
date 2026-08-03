from flask import Flask
from config import Config
from models import db, User

app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)


with app.app_context():

    db.create_all()

    admin = User.query.filter_by(
        email="admin@gmail.com"
    ).first()

    if not admin:

        admin = User(
            name="Administrator",
            email="admin@gmail.com",
            password="admin123",
            phone="9999999999",
            role="admin",
            approved=True
        )

        db.session.add(admin)
        db.session.commit()


@app.route("/")

def home():
    return """
    <h1>Trekking Management System</h1>

    <a href='/login'>Login</a><br>

    <a href='/register'>Register</a>
    """


if __name__ == "__main__":
    app.run(debug=True)
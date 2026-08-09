#from flask import Flask
#from flask import Flask, render_template, request, redirect, url_for
from flask import Flask, render_template, request, redirect, url_for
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
    return render_template("home.html")


@app.route("/login")
def login():
    return render_template("login.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]
        role = request.form["role"]

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            return "Email already registered"

        if role == "staff":
            approved = False
        else:
            approved = True

        new_user = User(
            name=name,
            email=email,
            phone=phone,
            password=password,
            role=role,
            approved=approved
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


if __name__ == "__main__":
    app.run(debug=True)
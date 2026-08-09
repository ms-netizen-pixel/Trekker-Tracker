from flask import Flask, render_template, request, redirect, url_for
from config import Config
from models import db, User, Trek, Booking


app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)


# Create database tables and admin account
with app.app_context():

    db.create_all()

    admin = User.query.filter_by(email="admin@gmail.com").first()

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


# Home page
@app.route("/")
def home():
    return render_template("home.html")


# Login
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if not user:
            return "User not found"

        if user.password != password:
            return "Incorrect password"

        if user.blacklisted:
            return "Your account has been blacklisted"

        if user.role == "staff" and not user.approved:
            return "Your staff account is waiting for admin approval"

        if user.role == "admin":
            return redirect(url_for("admin_dashboard"))

        elif user.role == "staff":
            return "Staff login successful"

        else:
            return "User login successful"

    return render_template("login.html")


# Registration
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


# Admin dashboard
@app.route("/admin/dashboard")
def admin_dashboard():

    trek_count = Trek.query.count()

    user_count = User.query.filter(
        User.role != "admin"
    ).count()

    booking_count = Booking.query.count()

    return render_template(
        "admin.html",
        trek_count=trek_count,
        user_count=user_count,
        booking_count=booking_count
    )


# View all treks
@app.route("/admin/treks")
def manage_treks():

    treks = Trek.query.all()

    return render_template(
        "managetrek.html",
        treks=treks
    )


# Add trek
@app.route("/admin/treks/add", methods=["GET", "POST"])
def add_trek():

    if request.method == "POST":

        name = request.form["name"]
        location = request.form["location"]
        difficulty = request.form["difficulty"]
        duration = int(request.form["duration"])
        available_slots = int(request.form["available_slots"])
        status = request.form["status"]
        start_date = request.form["start_date"]
        end_date = request.form["end_date"]

        new_trek = Trek(
            name=name,
            location=location,
            difficulty=difficulty,
            duration=duration,
            slots=available_slots,
            available_slots=available_slots,
            status=status,
            start_date=start_date,
            end_date=end_date
        )

        db.session.add(new_trek)
        db.session.commit()

        return redirect(url_for("manage_treks"))

    return render_template("add_trek.html")


# Edit trek
@app.route("/admin/treks/edit/<int:trek_id>", methods=["GET", "POST"])
def edit_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    if request.method == "POST":

        trek.name = request.form["name"]
        trek.location = request.form["location"]
        trek.difficulty = request.form["difficulty"]
        trek.duration = int(request.form["duration"])
        trek.available_slots = int(request.form["available_slots"])
        trek.status = request.form["status"]
        trek.start_date = request.form["start_date"]
        trek.end_date = request.form["end_date"]
        trek.description = request.form["description"]

        db.session.commit()

        return redirect(url_for("manage_treks"))

    return render_template("edittrek.html", trek=trek)


# Delete trek
@app.route("/admin/treks/delete/<int:trek_id>")
def delete_trek(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    db.session.delete(trek)
    db.session.commit()

    return redirect(url_for("manage_treks"))




# Manage staff
@app.route("/admin/staff")
def manage_staff():

    staff_members = User.query.filter_by(role="staff").all()

    return render_template(
        "managestaff.html",
        staff_members=staff_members
    )


# Approve staff
@app.route("/admin/staff/approve/<int:staff_id>")
def approve_staff(staff_id):

    staff = User.query.get_or_404(staff_id)

    staff.approved = True

    db.session.commit()

    return redirect(url_for("manage_staff"))


# Blacklist staff
@app.route("/admin/staff/blacklist/<int:staff_id>")
def blacklist_staff(staff_id):

    staff = User.query.get_or_404(staff_id)

    staff.blacklisted = True

    db.session.commit()

    return redirect(url_for("manage_staff"))


# Unblacklist staff
@app.route("/admin/staff/unblacklist/<int:staff_id>")
def unblacklist_staff(staff_id):

    staff = User.query.get_or_404(staff_id)

    staff.blacklisted = False

    db.session.commit()

    return redirect(url_for("manage_staff"))
if __name__ == "__main__":
    app.run(debug=True)
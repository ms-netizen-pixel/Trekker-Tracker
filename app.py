from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from models import db, User, Trek, Booking
from datetime import date


app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)


def isadmin():
    return session.get("role") == "admin"


def isstaff():
    return session.get("role") == "staff"


def isuser():
    return session.get("role") == "user"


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


@app.route("/user-guide")
def userguide():
    return render_template("userguide.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        u = User.query.filter_by(
            email=email
        ).first()

        if not u:
            return "User not found"

        if u.password != password:
            return "Incorrect password"

        if u.blacklisted:
            return "Your account has been blacklisted"

        if u.role == "staff" and not u.approved:
            return "Your staff account is waiting for admin approval"

        session["userid"] = u.id
        session["role"] = u.role

        if u.role == "admin":
            return redirect(url_for("admindashboard"))

        elif u.role == "staff":
            return redirect(url_for("staffdashboard"))

        else:
            return redirect(url_for("userdashboard"))

    return render_template("login.html")


@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]
        role = request.form["role"]

        if not phone.isdigit() or len(phone) != 10:
            return "Phone number must contain exactly 10 digits"

        oldu = User.query.filter_by(
            email=email
        ).first()

        if oldu:
            return "Email already registered"

        if role == "staff":
            approved = False
        else:
            approved = True

        newu = User(
            name=name,
            email=email,
            phone=phone,
            password=password,
            role=role,
            approved=approved
        )

        db.session.add(newu)
        db.session.commit()

        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/admin/dashboard")
def admindashboard():

    if not isadmin():
        return redirect(url_for("login"))

    tcount = Trek.query.count()

    ucount = User.query.filter(
        User.role != "admin"
    ).count()

    bcount = Booking.query.count()

    return render_template(
        "admin.html",
        tcount=tcount,
        ucount=ucount,
        bcount=bcount
    )


@app.route("/admin/treks")
def managetreks():

    if not isadmin():
        return redirect(url_for("login"))

    search = request.args.get(
        "search",
        ""
    )

    if search:
        treks = Trek.query.filter(
            Trek.name.contains(search)
        ).all()

    else:
        treks = Trek.query.all()

    return render_template(
        "managetrek.html",
        treks=treks,
        search=search
    )


@app.route("/admin/treks/add", methods=["GET", "POST"])
def addtrek():

    if not isadmin():
        return redirect(url_for("login"))

    if request.method == "POST":

        name = request.form["name"]
        location = request.form["location"]
        difficulty = request.form["difficulty"]
        duration = int(request.form["duration"])
        avslots = int(request.form["avslots"])
        status = request.form["status"]
        startdate = request.form["startdate"]
        enddate = request.form["enddate"]

        t = Trek(
            name=name,
            location=location,
            difficulty=difficulty,
            duration=duration,
            slots=avslots,
            avslots=avslots,
            status=status,
            startdate=startdate,
            enddate=enddate
        )

        db.session.add(t)
        db.session.commit()

        return redirect(url_for("managetreks"))

    return render_template("add_trek.html")


@app.route(
    "/admin/treks/edit/<int:trekid>",
    methods=["GET", "POST"]
)
def edittrek(trekid):

    if not isadmin():
        return redirect(url_for("login"))

    t = Trek.query.get_or_404(trekid)

    if request.method == "POST":

        t.name = request.form["name"]
        t.location = request.form["location"]
        t.difficulty = request.form["difficulty"]
        t.duration = int(request.form["duration"])
        t.avslots = int(request.form["avslots"])
        t.status = request.form["status"]
        t.startdate = request.form["startdate"]
        t.enddate = request.form["enddate"]
        t.description = request.form["description"]

        db.session.commit()

        return redirect(url_for("managetreks"))

    return render_template(
        "edittrek.html",
        t=t
    )


@app.route("/admin/treks/delete/<int:trekid>")
def deletetrek(trekid):

    if not isadmin():
        return redirect(url_for("login"))

    t = Trek.query.get_or_404(trekid)

    db.session.delete(t)
    db.session.commit()

    return redirect(url_for("managetreks"))


@app.route("/admin/staff")
def managestaff():

    if not isadmin():
        return redirect(url_for("login"))

    search = request.args.get(
        "search",
        ""
    )

    if search:

        stafflist = User.query.filter(
            User.role == "staff",
            User.name.contains(search)
        ).all()

    else:

        stafflist = User.query.filter_by(
            role="staff"
        ).all()

    return render_template(
        "managestaff.html",
        stafflist=stafflist,
        search=search
    )


@app.route("/admin/staff/approve/<int:staffid>")
def approvestaff(staffid):

    if not isadmin():
        return redirect(url_for("login"))

    s = User.query.get_or_404(staffid)

    s.approved = True

    db.session.commit()

    return redirect(url_for("managestaff"))


@app.route("/admin/staff/blacklist/<int:staffid>")
def blackliststaff(staffid):

    if not isadmin():
        return redirect(url_for("login"))

    s = User.query.get_or_404(staffid)

    s.blacklisted = True

    db.session.commit()

    return redirect(url_for("managestaff"))


@app.route("/admin/staff/unblacklist/<int:staffid>")
def unblackliststaff(staffid):

    if not isadmin():
        return redirect(url_for("login"))

    s = User.query.get_or_404(staffid)

    s.blacklisted = False

    db.session.commit()

    return redirect(url_for("managestaff"))


@app.route("/admin/users")
def manageusers():

    if not isadmin():
        return redirect(url_for("login"))

    search = request.args.get(
        "search",
        ""
    )

    if search:

        users = User.query.filter(
            User.role == "user",
            User.name.contains(search)
        ).all()

    else:

        users = User.query.filter_by(
            role="user"
        ).all()

    return render_template(
        "manageusers.html",
        users=users,
        search=search
    )


@app.route("/admin/users/blacklist/<int:userid>")
def blacklistuser(userid):

    if not isadmin():
        return redirect(url_for("login"))

    u = User.query.get_or_404(userid)

    u.blacklisted = True

    db.session.commit()

    return redirect(url_for("manageusers"))


@app.route("/admin/users/unblacklist/<int:userid>")
def unblacklistuser(userid):

    if not isadmin():
        return redirect(url_for("login"))

    u = User.query.get_or_404(userid)

    u.blacklisted = False

    db.session.commit()

    return redirect(url_for("manageusers"))


@app.route(
    "/admin/treks/assign/<int:trekid>",
    methods=["GET", "POST"]
)
def assignstaff(trekid):

    if not isadmin():
        return redirect(url_for("login"))

    t = Trek.query.get_or_404(trekid)

    stafflist = User.query.filter_by(
        role="staff",
        approved=True,
        blacklisted=False
    ).all()

    if request.method == "POST":

        staffid = int(
            request.form["staffid"]
        )

        t.staffid = staffid

        db.session.commit()

        return redirect(url_for("managetreks"))

    return render_template(
        "assignstaff.html",
        t=t,
        stafflist=stafflist
    )


@app.route("/admin/bookings")
def managebookings():

    if not isadmin():
        return redirect(url_for("login"))

    bookings = Booking.query.all()

    return render_template(
        "managebookings.html",
        bookings=bookings
    )


@app.route("/user/dashboard")
def userdashboard():

    if not isuser():
        return redirect(url_for("login"))

    location = request.args.get("location")
    difficulty = request.args.get("difficulty")

    treks = Trek.query.filter_by(
        status="Open"
    )

    if location:

        treks = treks.filter(
            Trek.location.ilike(
                "%" + location + "%"
            )
        )

    if difficulty:

        treks = treks.filter_by(
            difficulty=difficulty
        )

    treks = treks.all()

    return render_template(
        "user.html",
        treks=treks
    )


@app.route("/user/book/<int:trekid>")
def booktrek(trekid):

    if not isuser():
        return redirect(url_for("login"))

    t = Trek.query.get_or_404(trekid)

    userid = session["userid"]

    if t.status != "Open":
        return "This trek is not open for booking"

    if t.avslots <= 0:
        return "No slots available"

    oldb = Booking.query.filter_by(
        userid=userid,
        trekid=trekid,
        status="Booked"
    ).first()

    if oldb:
        return "You have already booked this trek"

    b = Booking(
        userid=userid,
        trekid=trekid,
        bookdate=date.today().isoformat(),
        status="Booked"
    )

    t.avslots -= 1

    db.session.add(b)
    db.session.commit()

    return redirect(url_for("mybookings"))


@app.route("/user/cancel/<int:bookid>")
def cancelbooking(bookid):

    if not isuser():
        return redirect(url_for("login"))

    b = Booking.query.get_or_404(bookid)

    if b.userid != session["userid"]:
        return "You cannot cancel this booking"

    if b.status != "Booked":
        return "This booking cannot be cancelled"

    t = Trek.query.get_or_404(
        b.trekid
    )

    b.status = "Cancelled"

    t.avslots += 1

    db.session.commit()

    return redirect(url_for("mybookings"))


@app.route("/user/bookings")
def mybookings():

    if not isuser():
        return redirect(url_for("login"))

    bookings = Booking.query.filter_by(
        userid=session["userid"]
    ).all()

    return render_template(
        "mybookings.html",
        bookings=bookings
    )


@app.route(
    "/user/profile",
    methods=["GET", "POST"]
)
def editprofile():

    if not isuser():
        return redirect(url_for("login"))

    u = User.query.get_or_404(
        session["userid"]
    )

    if request.method == "POST":

        u.name = request.form["name"]
        u.phone = request.form["phone"]

        if not u.phone.isdigit() or len(u.phone) != 10:
            return "Phone number must contain exactly 10 digits"

        db.session.commit()

        return redirect(url_for("userdashboard"))

    return render_template(
        "editprofile.html",
        u=u
    )


@app.route("/staff/dashboard")
def staffdashboard():

    if not isstaff():
        return redirect(url_for("login"))

    staffid = session["userid"]

    treks = Trek.query.filter_by(
        staffid=staffid
    ).all()

    return render_template(
        "staff.html",
        treks=treks
    )


@app.route(
    "/staff/trek/<int:trekid>",
    methods=["GET", "POST"]
)
def stafftrek(trekid):

    if not isstaff():
        return redirect(url_for("login"))

    t = Trek.query.get_or_404(trekid)

    if t.staffid != session["userid"]:
        return "You are not assigned to this trek"

    if request.method == "POST":

        t.avslots = int(
            request.form["avslots"]
        )

        t.status = request.form["status"]

        if t.status == "Completed":

            bookings = Booking.query.filter_by(
                trekid=t.id,
                status="Booked"
            ).all()

            for b in bookings:
                b.status = "Completed"

        db.session.commit()

        return redirect(url_for("staffdashboard"))

    return render_template(
        "stafftrek.html",
        t=t
    )


@app.route("/staff/trek/<int:trekid>/participants")
def participants(trekid):

    if not isstaff():
        return redirect(url_for("login"))

    t = Trek.query.get_or_404(trekid)

    if t.staffid != session["userid"]:
        return "You are not assigned to this trek"

    bookings = Booking.query.filter_by(
        trekid=t.id
    ).all()

    return render_template(
        "participants.html",
        t=t,
        bookings=bookings
    )


if __name__ == "__main__":
    app.run(debug=True)


'''
from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from models import db, User, Trek, Booking
from datetime import date


app = Flask(__name__)

app.config.from_object(Config)

db.init_app(app)
def is_admin():
    return session.get("role") == "admin"


def is_staff():
    return session.get("role") == "staff"


def is_user():
    return session.get("role") == "user"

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

@app.route("/user-guide")
def user_guide():
    return render_template("userguide.html")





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

        # Remember logged in user
        session["user_id"] = user.id
        session["role"] = user.role

        if user.role == "admin":
            return redirect(url_for("admin_dashboard"))

        elif user.role == "staff":
            return redirect(url_for("staff_dashboard"))

        else:
            return redirect(url_for("user_dashboard"))

    return render_template("login.html")


# Logout
@app.route("/logout")
def logout():

    session.clear()

    return redirect(url_for("login"))


# Registration
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        if not phone.isdigit() or len(phone) != 10:
            return "Phone number must contain exactly 10 digits"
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


# ---------------- ADMIN ----------------


# Admin dashboard
@app.route("/admin/dashboard")
def admin_dashboard():
    if not is_admin():
        return redirect(url_for("login"))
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

    search = request.args.get("search", "")

    if search:
        treks = Trek.query.filter(
            Trek.name.contains(search)
        ).all()
    else:
        treks = Trek.query.all()

    return render_template(
        "managetrek.html",
        treks=treks,
        search=search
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

    return render_template(
        "edittrek.html",
        trek=trek
    )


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

    search = request.args.get("search", "")

    if search:
        staff_members = User.query.filter(
            User.role == "staff",
            User.name.contains(search)
        ).all()
    else:
        staff_members = User.query.filter_by(role="staff").all()

    return render_template(
        "managestaff.html",
        staff_members=staff_members,
        search=search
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


# Manage users
@app.route("/admin/users")
#@app.route("/admin/users")
def manage_users():

    search = request.args.get("search", "")

    if search:
        users = User.query.filter(
            User.role == "user",
            User.name.contains(search)
        ).all()
    else:
        users = User.query.filter_by(role="user").all()

    return render_template(
        "manageusers.html",
        users=users,
        search=search
    )


# Blacklist user
@app.route("/admin/users/blacklist/<int:user_id>")
def blacklist_user(user_id):

    user = User.query.get_or_404(user_id)

    user.blacklisted = True

    db.session.commit()

    return redirect(url_for("manage_users"))


# Unblacklist user
@app.route("/admin/users/unblacklist/<int:user_id>")
def unblacklist_user(user_id):

    user = User.query.get_or_404(user_id)

    user.blacklisted = False

    db.session.commit()

    return redirect(url_for("manage_users"))


# Assign staff to trek
@app.route("/admin/treks/assign/<int:trek_id>", methods=["GET", "POST"])
def assign_staff(trek_id):

    trek = Trek.query.get_or_404(trek_id)

    staff_members = User.query.filter_by(
        role="staff",
        approved=True,
        blacklisted=False
    ).all()

    if request.method == "POST":

        staff_id = int(request.form["staff_id"])

        trek.staff_id = staff_id

        db.session.commit()

        return redirect(url_for("manage_treks"))

    return render_template(
        "assignstaff.html",
        trek=trek,
        staff_members=staff_members
    )


# View all bookings
@app.route("/admin/bookings")
def manage_bookings():

    bookings = Booking.query.all()

    return render_template(
        "managebookings.html",
        bookings=bookings
    )


# ---------------- USER ----------------


# User dashboard
@app.route("/user/dashboard")
def user_dashboard():

    if not is_user():
        return redirect(url_for("login"))

    location = request.args.get("location")
    difficulty = request.args.get("difficulty")

    treks = Trek.query.filter_by(
        status="Open"
    )

    if location:
        treks = treks.filter(
            Trek.location.ilike("%" + location + "%")
        )

    if difficulty:
        treks = treks.filter_by(
            difficulty=difficulty
        )

    treks = treks.all()

    return render_template(
        "user.html",
        treks=treks
    )


# Book a trek
@app.route("/user/book/<int:trek_id>")
def book_trek(trek_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    trek = Trek.query.get_or_404(trek_id)

    user_id = session["user_id"]

    # Only open treks can be booked
    if trek.status != "Open":
        return "This trek is not open for booking"

    # Prevent overbooking
    if trek.available_slots <= 0:
        return "No slots available"

    # Prevent duplicate booking
    existing_booking = Booking.query.filter_by(
        user_id=user_id,
        trek_id=trek_id,
        status="Booked"
    ).first()

    if existing_booking:
        return "You have already booked this trek"

    booking = Booking(
        user_id=user_id,
        trek_id=trek_id,
        booking_date=date.today().isoformat(),
        status="Booked"
    )

    trek.available_slots -= 1

    db.session.add(booking)
    db.session.commit()

    return redirect(url_for("my_bookings"))


# User bookings and trek history
@app.route("/user/bookings")
def my_bookings():

    if "user_id" not in session:
        return redirect(url_for("login"))

    bookings = Booking.query.filter_by(
        user_id=session["user_id"]
    ).all()

    return render_template(
        "mybookings.html",
        bookings=bookings
    )


# Edit user profile
@app.route("/user/profile", methods=["GET", "POST"])
def edit_profile():

    if "user_id" not in session:
        return redirect(url_for("login"))

    user = User.query.get_or_404(
        session["user_id"]
    )

    if request.method == "POST":

        user.name = request.form["name"]
        user.phone = request.form["phone"]

        db.session.commit()

        return redirect(url_for("user_dashboard"))

    return render_template(
        "editprofile.html",
        user=user
    )

# Cancel booking
@app.route("/user/cancel/<int:booking_id>")
def cancel_booking(booking_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    booking = Booking.query.get_or_404(booking_id)

    # User can only cancel their own booking
    if booking.user_id != session["user_id"]:
        return "You cannot cancel this booking"

    if booking.status != "Booked":
        return "This booking cannot be cancelled"

    trek = Trek.query.get_or_404(booking.trek_id)

    booking.status = "Cancelled"

    # Give the slot back
    trek.available_slots += 1

    db.session.commit()

    return redirect(url_for("my_bookings"))
# ---------------- STAFF ----------------


# Staff dashboard
@app.route("/staff/dashboard")
def staff_dashboard():

    
    if "user_id" not in session:
        return redirect(url_for("login"))

    staff_id = session["user_id"]

    treks = Trek.query.filter_by(
        staff_id=staff_id
    ).all()

    return render_template(
        "staff.html",
        treks=treks
    )


# Staff manages assigned trek
@app.route("/staff/trek/<int:trek_id>", methods=["GET", "POST"])
def staff_manage_trek(trek_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    trek = Trek.query.get_or_404(trek_id)

    # Only assigned staff can manage this trek
    if trek.staff_id != session["user_id"]:
        return "You are not assigned to this trek"

    if request.method == "POST":

        trek.available_slots = int(
            request.form["available_slots"]
        )

        trek.status = request.form["status"]

        # Complete bookings when trek is completed
        if trek.status == "Completed":

            bookings = Booking.query.filter_by(
                trek_id=trek.id,
                status="Booked"
            ).all()

            for booking in bookings:
                booking.status = "Completed"

        db.session.commit()

        return redirect(url_for("staff_dashboard"))

    return render_template(
        "stafftrek.html",
        trek=trek
    )


# View trek participants
@app.route("/staff/trek/<int:trek_id>/participants")
def participants(trek_id):

    if "user_id" not in session:
        return redirect(url_for("login"))

    trek = Trek.query.get_or_404(trek_id)

    # Only assigned staff can view participants
    if trek.staff_id != session["user_id"]:
        return "You are not assigned to this trek"

    bookings = Booking.query.filter_by(
        trek_id=trek.id
    ).all()

    return render_template(
        "participants.html",
        trek=trek,
        bookings=bookings
    )

if __name__ == "__main__":
    app.run(debug=True)'''



from flask import Flask, render_template, request, redirect, url_for, session
from config import Config
from models import db, User, Trek, Booking
from datetime import date
from sqlalchemy import or_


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

    search = request.args.get("search", "")

    if search:

        if search.isdigit():

            treks = Trek.query.filter(
                or_(
                    Trek.name.contains(search),
                    Trek.id == int(search)
                )
            ).all()

        else:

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

    search = request.args.get("search", "")

    if search:

        if search.isdigit():

            stafflist = User.query.filter(
                User.role == "staff",
                or_(
                    User.name.contains(search),
                    User.id == int(search)
                )
            ).all()

        else:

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

    search = request.args.get("search", "")

    if search:

        if search.isdigit():

            users = User.query.filter(
                User.role == "user",
                or_(
                    User.name.contains(search),
                    User.id == int(search)
                )
            ).all()

        else:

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

    counts = {}

    for t in treks:

        count = Booking.query.filter_by(
            trekid=t.id
        ).filter(
            Booking.status != "Cancelled"
        ).count()

        counts[t.id] = count

    return render_template(
        "staff.html",
        treks=treks,
        counts=counts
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
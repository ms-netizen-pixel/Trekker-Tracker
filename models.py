from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()


class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    email = db.Column(db.String(100), unique=True)

    password = db.Column(db.String(200))

    phone = db.Column(db.String(20))

    role = db.Column(db.String(20))

    approved = db.Column(db.Boolean, default=True)

    blacklisted = db.Column(db.Boolean, default=False)


class Trek(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100))

    location = db.Column(db.String(100))

    difficulty = db.Column(db.String(20))

    duration = db.Column(db.Integer)

    slots = db.Column(db.Integer)

    avslots = db.Column(db.Integer)

    status = db.Column(db.String(20))

    startdate = db.Column(db.String(20))

    enddate = db.Column(db.String(20))

    description = db.Column(db.Text)

    staffid = db.Column(
        db.Integer,
        db.ForeignKey("user.id")
    )


class Booking(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    userid = db.Column(
        db.Integer,
        db.ForeignKey("user.id")
    )

    trekid = db.Column(
        db.Integer,
        db.ForeignKey("trek.id")
    )

    bookdate = db.Column(db.String(20))

    status = db.Column(db.String(20))
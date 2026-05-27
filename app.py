from flask import Flask, render_template, request, redirect, session, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from dotenv import load_dotenv
import google.generativeai as genai
import hashlib
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = "medalert_secret"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///medalert.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

genai.configure(
    api_key=os.getenv(
        "GEMINI_API_KEY"
    )
)

model = genai.GenerativeModel(
    "gemini-2.0-flash"
)


class User(db.Model):
    id = db.Column(
        db.Integer,
        primary_key=True
    )

    username = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    password = db.Column(
        db.String(200),
        nullable=False
    )

    medicines = db.relationship(
        "Medicine",
        backref="user",
        cascade="all, delete",
        lazy=True
    )


class Medicine(db.Model):

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    dosage = db.Column(
        db.String(100),
        nullable=False
    )

    timing = db.Column(
        db.String(100),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default="Pending"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.id"),
        nullable=False
    )


def hash_password(password):
    return hashlib.sha256(
        password.encode()
    ).hexdigest()


def ai_insight(medicines):

    pending = len([
        m for m in medicines
        if m.status == "Pending"
    ])

    if pending >= 5:
        return "High pending medicines detected. Build a consistent medication routine."

    if pending >= 2:
        return "Some medicines are pending. Consistency improves treatment outcomes."

    return "Great medicine adherence detected."


with app.app_context():
    db.create_all()


@app.route("/", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        action = request.form["action"]

        username = request.form["username"]

        password = hash_password(
            request.form["password"]
        )

        if action == "register":

            existing = User.query.filter_by(
                username=username
            ).first()

            if existing:

                flash(
                    "Username already exists",
                    "error"
                )

                return redirect("/")

            user = User(
                username=username,
                password=password
            )

            db.session.add(user)
            db.session.commit()

            flash(
                "Registered Successfully",
                "success"
            )

            return redirect("/")

        if action == "login":

            user = User.query.filter_by(
                username=username,
                password=password
            ).first()

            if user:

                session["user_id"] = user.id

                flash(
                    "Login Successful",
                    "success"
                )

                return redirect("/dashboard")

            flash(
                "Invalid Credentials",
                "error"
            )

    return render_template(
        "login.html"
    )


@app.route(
    "/dashboard",
    methods=["GET", "POST"]
)
def dashboard():

    if "user_id" not in session:
        return redirect("/")

    if request.method == "POST":

        medicine = Medicine(
            name=request.form["name"],
            dosage=request.form["dosage"],
            timing=request.form["timing"],
            user_id=session["user_id"]
        )

        db.session.add(medicine)
        db.session.commit()

        flash(
            "Medicine Added",
            "success"
        )

        return redirect("/dashboard")

    medicines = Medicine.query.filter_by(
        user_id=session["user_id"]
    ).all()

    total = len(medicines)

    taken = len([
        m for m in medicines
        if m.status == "Taken"
    ])

    pending = len([
        m for m in medicines
        if m.status == "Pending"
    ])

    insight = ai_insight(
        medicines
    )

    return render_template(
        "dashboard.html",
        medicines=medicines,
        total=total,
        taken=taken,
        pending=pending,
        insight=insight,
        chatbot_reply=""
    )


@app.route(
    "/assistant",
    methods=["POST"]
)
def assistant():

    if "user_id" not in session:
        return redirect("/")

    question = request.form["question"]

    medicines = Medicine.query.filter_by(
        user_id=session["user_id"]
    ).all()

    total = len(medicines)

    taken = len([
        m for m in medicines
        if m.status == "Taken"
    ])

    pending = len([
        m for m in medicines
        if m.status == "Pending"
    ])

    insight = ai_insight(
        medicines
    )

    try:

        prompt = f"""
        You are MedAlert AI, a healthcare assistant.

        Give safe, general health guidance.
        Never diagnose diseases.
        Encourage consulting doctors.

        User question:
        {question}
        """

        response = model.generate_content(
            prompt
        )

        chatbot_reply = response.text

    except Exception:

        chatbot_reply = (
            "AI guidance is temporarily unavailable. "
            "Please try again in a few moments."
        )

    return render_template(
        "dashboard.html",
        medicines=medicines,
        total=total,
        taken=taken,
        pending=pending,
        insight=insight,
        chatbot_reply=chatbot_reply
    )


@app.route("/take/<int:id>")
def take(id):

    if "user_id" not in session:
        return redirect("/")

    medicine = Medicine.query.get_or_404(id)

    if medicine.user_id != session["user_id"]:
        return redirect("/dashboard")

    medicine.status = "Taken"

    db.session.commit()

    flash(
        "Marked as Taken",
        "success"
    )

    return redirect("/dashboard")


@app.route("/delete/<int:id>")
def delete(id):

    if "user_id" not in session:
        return redirect("/")

    medicine = Medicine.query.get_or_404(id)

    if medicine.user_id != session["user_id"]:
        return redirect("/dashboard")

    db.session.delete(medicine)
    db.session.commit()

    flash(
        "Medicine Deleted",
        "error"
    )

    return redirect("/dashboard")


@app.route("/logout")
def logout():

    session.clear()

    flash(
        "Logged Out",
        "success"
    )

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
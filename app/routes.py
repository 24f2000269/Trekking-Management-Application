from flask import render_template, request, redirect, url_for, flash, session
from streamlit import user
from app.models import User
from app import db

def register_routes(app):

    @app.route("/")
    def home():
        return render_template("home.html")
    
    
    
    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            email = request.form["email"]
            password = request.form["password"]

            user = User.query.filter_by(email=email).first()
            if not user:
                flash("Invalid Email!", "danger")
                return redirect(url_for("login"))
            if not user.check_password(password):
                flash("Invalid Password!", "danger")
                return redirect(url_for("login"))
            if user.role == "STAFF" and user.status != "Approved":
                flash("Waiting for Admin Approval!", "warning")
                return redirect(url_for("login"))
            
            session["user_id"] = user.id
            session["name"] = user.name
            session["role"] = user.role

            if user.role == "ADMIN":
                return redirect(url_for("admin_dashboard"))
            elif user.role == "STAFF":
                return redirect(url_for("staff_dashboard"))
            else:
                return redirect(url_for("user_dashboard"))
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
                flash("Email already exists!", "danger")
                return redirect(url_for("register"))

            if role == "STAFF":
                status = "Pending"
            else:
                status = "Approved"

            user = User(name=name,email=email,phone=phone,role=role,status=status)
            user.set_password(password)

            db.session.add(user)
            db.session.commit()

            flash("Registration Successful! Please Login.", "success")
            return redirect(url_for("login"))

        return render_template("register.html")
    
    
    @app.route("/admin/dashboard")
    def admin_dashboard():
        if "user_id" not in session or session.get("role") != "ADMIN":
            flash("Unauthorized Access!", "danger")
            return redirect(url_for("login"))
        return render_template("admin_dashboard.html")


    @app.route("/staff/dashboard")
    def staff_dashboard():
        if "user_id" not in session or session.get("role") != "STAFF":
            flash("Unauthorized Access!", "danger")
            return redirect(url_for("login"))
        return render_template("staff_dashboard.html")


    @app.route("/user/dashboard")
    def user_dashboard():
        if "user_id" not in session or session.get("role") != "USER":
            flash("Unauthorized Access!", "danger")
            return redirect(url_for("login"))
        return render_template("user_dashboard.html")
    

    @app.route("/logout")
    def logout():
        session.clear()
        flash("Logged out successfully!", "success")
        return redirect(url_for("login"))
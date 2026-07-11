from flask import render_template, request, redirect, url_for, session
from streamlit import user
from app.models import User, Trek, Booking
from app import db
from datetime import datetime

def admin_required():
    if "user_id" not in session:
        return redirect(url_for("login"))
    if session["role"] != "ADMIN":
        return redirect(url_for("login"))
    return None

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
                return render_template("invalid_email.html")
            if not user.check_password(password):
                return render_template("incorrect_password.html")
            if user.status == "Blocked":
                return render_template("blocked_user.html")
            if user.role == "STAFF" and user.status != "Approved":
                return render_template("staff_pending.html")
            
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
                return render_template("already_exists.html")

            if role == "STAFF":
                status = "Pending"
            else:
                status = "Approved"

            user = User(name=name,email=email,phone=phone,role=role,status=status)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()

            return redirect(url_for("login"))
        return render_template("register.html")
    
    
    @app.route("/admin/dashboard")
    def admin_dashboard():
        response = admin_required()
        if response:
            return response
        total_treks = Trek.query.count()
        total_users = User.query.filter_by(role="TREKKER").count()
        total_staff = User.query.filter_by(role="STAFF").count()
        total_bookings = Booking.query.count()
        return render_template("admin_dashboard.html",total_treks=total_treks,total_users=total_users,total_staff=total_staff,total_bookings=total_bookings)
    
    @app.route("/admin/treks",methods=["GET","POST"])
    def manage_treks():
        response = admin_required()
        if response:
            return response
        
        if request.method == "POST":
            trek = Trek(
                name=request.form["name"],
                location=request.form["location"],
                difficulty=request.form["difficulty"],
                duration=request.form["duration"],
                total_slots=request.form["total_slots"],
                available_slots=request.form["available_slots"],
                status=request.form["status"],
                start_date=datetime.strptime(request.form["start_date"],"%Y-%m-%d").date(),
                end_date=datetime.strptime(request.form["end_date"],"%Y-%m-%d").date(),
                )
            db.session.add(trek)
            db.session.commit()

            return redirect(url_for("manage_treks"))
        search = request.args.get("search")
        if search:
            treks = Trek.query.filter(Trek.name.contains(search)).all()
        else:
            treks = Trek.query.all()
        approved_staff = User.query.filter_by(role="STAFF",status="Approved").all()
        return render_template("manage_treks.html",treks=treks,approved_staff=approved_staff)
    
    @app.route("/admin/treks/delete/<int:trek_id>")
    def delete_trek(trek_id):
        response = admin_required()
        if response:
            return response
        trek = Trek.query.get(trek_id)
        db.session.delete(trek)
        db.session.commit()
        return redirect(url_for("manage_treks"))
    
    @app.route("/admin/treks/edit/<int:trek_id>", methods=["GET", "POST"])
    def edit_trek(trek_id):
        response = admin_required()
        if response:
            return response
        
        trek = Trek.query.get(trek_id)
        
        if request.method == "POST":
            trek.name = request.form["name"]
            trek.location = request.form["location"]
            trek.difficulty = request.form["difficulty"]
            trek.duration = int(request.form["duration"])
            trek.total_slots = int(request.form["total_slots"])
            trek.available_slots = int(request.form["available_slots"])
            trek.status = request.form["status"]
            trek.start_date = datetime.strptime(request.form["start_date"],"%Y-%m-%d").date()
            trek.end_date = datetime.strptime(request.form["end_date"],"%Y-%m-%d").date()
            
            db.session.commit()
            return redirect(url_for("manage_treks"))
        return render_template("edit_trek.html",trek=trek
        )
    
    
    @app.route("/admin/staff")
    def manage_staff():
        response = admin_required()
        if response:
            return response
        search = request.args.get("search")
        if search:
            staff_members = User.query.filter(
        User.role == "STAFF",
        User.name.contains(search)).all()
        else:
            staff_members = User.query.filter_by(role="STAFF").all()
        return render_template("manage_staff.html",staff_members=staff_members)
    
    @app.route("/admin/staff/approve/<int:staff_id>")
    def approve_staff(staff_id):
        admin_check = admin_required()
        if admin_check:
            return admin_check
        
        staff = User.query.get(staff_id)

        if staff is None:
            return "Staff Not Found"
        staff.status = "Approved"
        db.session.commit()
        return redirect(url_for("manage_staff"))
    
    @app.route("/admin/staff/block/<int:staff_id>")
    def block_staff(staff_id):
        response = admin_required()
        if response:
            return response
        staff = User.query.get(staff_id)
        
        if staff is None:
            return "Staff Not Found"
        staff.status = "Blocked"
        db.session.commit()
        return redirect(url_for("manage_staff"))
    
    @app.route("/admin/staff/delete/<int:staff_id>")
    def delete_staff(staff_id):
        response = admin_required()
        if response:
            return response
        staff = User.query.get(staff_id)

        if staff is None:
            return "Staff Not Found"
        db.session.delete(staff)
        db.session.commit()
        return redirect(url_for("manage_staff"))
    
    @app.route("/admin/assign_staff/<int:trek_id>", methods=["POST"])
    def assign_staff(trek_id):
        response = admin_required()
        if response:
            return response

        trek = Trek.query.get(trek_id)
        if trek is None:
            return "Trek Not Found"
        
        staff_id = request.form["staff_id"]
        trek.assigned_staff_id = staff_id
        db.session.commit()
        return redirect(url_for("manage_treks"))

    @app.route("/admin/bookings")
    def manage_bookings():
        response = admin_required()
        if response:
            return response
        bookings = Booking.query.all()
        return render_template("manage_bookings.html",bookings=bookings)
    
    @app.route("/admin/users")
    def manage_users():
        response = admin_required()
        if response:
            return response
        search = request.args.get("search")
        if search:
            trekkers = User.query.filter(
        User.role == "TREKKER",
        User.name.contains(search)).all()
        else:
            trekkers = User.query.filter_by(role="TREKKER").all()
        return render_template("manage_users.html",trekkers=trekkers)
    
    @app.route("/admin/user/activate/<int:user_id>")
    def activate_user(user_id):
        response = admin_required()

        if response:
            return response
        user = User.query.get(user_id)
        if user is None:
            return "User Not Found"

        user.status = "Approved"
        db.session.commit()
        return redirect(url_for("manage_users"))
    
    @app.route("/admin/user/block/<int:user_id>")
    def block_user(user_id):
        response = admin_required()
        if response:
            return response
        user = User.query.get(user_id)
        if user is None:
            return "User Not Found"

        user.status = "Blocked"
        db.session.commit()
        return redirect(url_for("manage_users"))
    
    @app.route("/admin/user/delete/<int:user_id>")
    def delete_user(user_id):
        response = admin_required()
        if response:
            return response
        user = User.query.get(user_id)
        if user is None:
            return "User Not Found"

        db.session.delete(user)
        db.session.commit()
        return redirect(url_for("manage_users"))

    @app.route("/staff/dashboard")
    def staff_dashboard():
        if "user_id" not in session or session.get("role") != "STAFF":
            return redirect(url_for("login"))
        return render_template("staff_dashboard.html")


    @app.route("/user/dashboard")
    def user_dashboard():
        if "user_id" not in session or session.get("role") != "TREKKER":
            return redirect(url_for("login"))
        return render_template("user_dashboard.html")
    

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))
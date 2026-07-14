from flask import render_template, request, redirect, url_for, session
from app.models import User, Trek, Booking
from app import db
from datetime import datetime

# general  routes--------------------------------------------------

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

            exist_user = User.query.filter_by(email=email).first()
            if exist_user:
                return render_template("already_exists.html")
            if role not in ["STAFF", "TREKKER"]:
                return "Invalid Role"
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

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

#admin functions-------------------------------------------------------------

    @app.route("/admin/dashboard")
    def admin_dashboard():
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        total_treks = Trek.query.count()
        total_users = User.query.filter_by(role="TREKKER").count()
        total_staff = User.query.filter_by(role="STAFF").count()
        total_bookings = Booking.query.count()
        return render_template("admin_dashboard.html",total_treks=total_treks,total_users=total_users,total_staff=total_staff,total_bookings=total_bookings)
    
    @app.route("/admin/treks",methods=["GET","POST"])
    def manage_treks():
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))

        if request.method == "POST":

            total_slots = int(request.form["total_slots"])
            available_slots = int(request.form["available_slots"])

            if available_slots < 0:
                return "Available slots cannot be negative."

            if available_slots > total_slots:
                return "Available slots cannot exceed total slots."

            trek = Trek(
                name=request.form["name"],
                location=request.form["location"],
                difficulty=request.form["difficulty"],
                duration=int(request.form["duration"]),
                total_slots=total_slots,
                available_slots=available_slots,
                status=request.form["status"],
                start_date=datetime.strptime(
                    request.form["start_date"],
                    "%Y-%m-%d"
                ).date(),
                end_date=datetime.strptime(
                    request.form["end_date"],
                    "%Y-%m-%d"
                ).date(),
            )

            db.session.add(trek)
            db.session.commit()

            return redirect(url_for("manage_treks"))
        search = request.args.get("search")
        if search:
            treks = Trek.query.filter(Trek.name.contains(search) | Trek.location.contains(search)).all()
        else:
            treks = Trek.query.all()
        approved_staff = User.query.filter_by(role="STAFF",status="Approved").all()
        return render_template("manage_treks.html",treks=treks,approved_staff=approved_staff)
    
    @app.route("/admin/treks/edit/<int:trek_id>", methods=["GET", "POST"])
    def edit_trek(trek_id):
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        
        trek = Trek.query.get(trek_id)
        if trek is None:
            return "Trek Not Found"
        
        if request.method == "POST":

            trek.name = request.form["name"]
            trek.location = request.form["location"]
            trek.difficulty = request.form["difficulty"]
            trek.duration = int(request.form["duration"])

            total_slots = int(request.form["total_slots"])
            available_slots = int(request.form["available_slots"])

            if available_slots < 0:
                return "Available slots cannot be negative."

            if available_slots > total_slots:
                return "Available slots cannot exceed total slots."

            trek.total_slots = total_slots
            trek.available_slots = available_slots

            trek.status = request.form["status"]

            trek.start_date = datetime.strptime(
                request.form["start_date"],
                "%Y-%m-%d"
            ).date()

            trek.end_date = datetime.strptime(
                request.form["end_date"],
                "%Y-%m-%d"
            ).date()

            db.session.commit()

            return redirect(url_for("manage_treks"))
        return render_template("edit_trek.html",trek=trek)

    @app.route("/admin/treks/delete/<int:trek_id>")
    def delete_trek(trek_id):
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))

        trek = Trek.query.get(trek_id)

        if trek is None:
            return "Trek Not Found"

        if trek.bookings:
            return "Cannot delete trek. Bookings already exist."

        db.session.delete(trek)
        db.session.commit()

        return redirect(url_for("manage_treks"))

    @app.route("/admin/assign_staff/<int:trek_id>", methods=["POST"])
    def assign_staff(trek_id):
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))

        trek = Trek.query.get(trek_id)
        if trek is None:
            return "Trek Not Found"
        
        staff_id = int(request.form["staff_id"])
        staff = User.query.filter_by(id=staff_id,role="STAFF",status="Approved").first()
        if staff is None:
            return "Invalid Staff"

        trek.assigned_staff_id = staff_id
        db.session.commit()
        return redirect(url_for("manage_treks"))

    @app.route("/admin/staff")
    def manage_staff():
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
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
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        staff = User.query.get(staff_id)

        if staff is None:
            return "Staff Not Found"
        staff.status = "Approved"
        db.session.commit()
        return redirect(url_for("manage_staff"))
    
    @app.route("/admin/staff/block/<int:staff_id>")
    def block_staff(staff_id):
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        staff = User.query.get(staff_id)
        
        if staff is None:
            return "Staff Not Found"
        staff.status = "Blocked"
        db.session.commit()
        return redirect(url_for("manage_staff"))
    
    @app.route("/admin/staff/delete/<int:staff_id>")
    def delete_staff(staff_id):
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        staff = User.query.get(staff_id)

        if staff is None:
            return "Staff Not Found"

        if staff.assigned_treks:
            return "Cannot delete staff. Staff is assigned to trek(s)."

        db.session.delete(staff)
        db.session.commit()
        return redirect(url_for("manage_staff"))

    @app.route("/admin/users")
    def manage_users():
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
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
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        
        user = User.query.get(user_id)
        if user is None:
            return "User Not Found"

        user.status = "Approved"
        db.session.commit()
        return redirect(url_for("manage_users"))
    
    @app.route("/admin/user/block/<int:user_id>")
    def block_user(user_id):
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        user = User.query.get(user_id)
        if user is None:
            return "User Not Found"

        user.status = "Blocked"
        db.session.commit()
        return redirect(url_for("manage_users"))
    
    @app.route("/admin/user/delete/<int:user_id>")
    def delete_user(user_id):
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        
        user = User.query.get(user_id)

        if user is None:
            return "User Not Found"

        if user.bookings:
            return "Cannot delete user. Booking history exists."

        db.session.delete(user)
        db.session.commit()

        return redirect(url_for("manage_users"))


    @app.route("/admin/bookings")
    def manage_bookings():
        if "user_id" not in session or session["role"] != "ADMIN":
            return redirect(url_for("login"))
        bookings = Booking.query.all()
        return render_template("manage_bookings.html",bookings=bookings)

    # staff functions------------------------------------------------------------------------------


    @app.route("/staff/dashboard")
    def staff_dashboard():
        if "user_id" not in session or session["role"] != "STAFF":
            return redirect(url_for("login"))

        staff_id = session["user_id"]
        assigned_treks = Trek.query.filter_by(assigned_staff_id=staff_id).all()
        return render_template("staff_dashboard.html",assigned_treks=assigned_treks)
    
    @app.route("/staff/profile", methods=["GET", "POST"])
    def staff_profile():
        if "user_id" not in session or session["role"] != "STAFF":
            return redirect(url_for("login"))

        staff = User.query.get(session["user_id"])
        if request.method == "POST":
            staff.name = request.form["name"]
            staff.phone = request.form["phone"]
            db.session.commit()
            return redirect(url_for("staff_dashboard"))

        return render_template("staff_profile.html",staff=staff)

    @app.route("/staff/update_slots/<int:trek_id>", methods=["POST"])
    def update_slots(trek_id):
        if "user_id" not in session or session["role"] != "STAFF":
            return redirect(url_for("login"))
        trek = Trek.query.get(trek_id)
        if trek is None:
            return "Trek Not Found"
        if trek.assigned_staff_id != session["user_id"]:
            return "Access Denied"
        new_slots = int(request.form["available_slots"])
        if new_slots < 0:
            return "Available slots cannot be negative."
        if new_slots > trek.total_slots:
            return "Available slots cannot exceed total slots."
        trek.available_slots = new_slots
        db.session.commit()
        return redirect(url_for("staff_dashboard"))
    
    @app.route("/staff/update_status/<int:trek_id>", methods=["POST"])
    def update_status(trek_id):
        if "user_id" not in session or session.get("role") != "STAFF":
            return redirect(url_for("login"))

        trek = Trek.query.get(trek_id)
        if trek is None:
            return "Trek Not Found"
        if trek.assigned_staff_id != session["user_id"]:
            return "Access Denied"

        trek.status = request.form["status"]
        db.session.commit()
        return redirect(url_for("staff_dashboard"))
    
    @app.route("/staff/participants/<int:trek_id>")
    def view_participants(trek_id):
        if "user_id" not in session or session["role"] != "STAFF":
            return redirect(url_for("login"))

        trek = Trek.query.get(trek_id)
        if trek is None:
            return "Trek Not Found"
        if trek.assigned_staff_id != session["user_id"]:
            return "Access Denied"
        participants = Booking.query.filter_by(trek_id=trek_id).all()

        return render_template("view_participants.html",trek=trek,participants=participants)

    @app.route("/staff/update_booking/<int:booking_id>", methods=["POST"])
    def update_booking(booking_id):
        if "user_id" not in session or session["role"] != "STAFF":
            return redirect(url_for("login"))
        booking = Booking.query.get(booking_id)
        if booking is None:
            return "Booking Not Found"
        if booking.trek.assigned_staff_id != session["user_id"]:
            return "Access Denied"
        old_status = booking.status
        new_status = request.form["status"]

        if old_status == "Booked" and new_status == "Cancelled":
            booking.trek.available_slots += 1

        elif old_status == "Cancelled" and new_status == "Booked":

            if booking.trek.available_slots <= 0:
                return "No slots available."

            booking.trek.available_slots -= 1

        booking.status = new_status

        db.session.commit()
        return redirect(url_for("view_participants",trek_id=booking.trek_id))
#user function----------------------------------------------------------------------------------------
    @app.route("/user/dashboard")
    def user_dashboard():
        if "user_id" not in session or session["role"] != "TREKKER":
            return redirect(url_for("login"))
        search = request.args.get("search")
        difficulty = request.args.get("difficulty")
        query = Trek.query.filter_by(status="Open")
        if search:
            query = query.filter((Trek.name.contains(search)) |(Trek.location.contains(search)))
        if difficulty:
            query = query.filter(Trek.difficulty == difficulty)
        
        treks = query.all()
        return render_template("user_dashboard.html",treks=treks)
      
    @app.route("/user/book/<int:trek_id>")
    def book_trek(trek_id):
        if "user_id" not in session or session["role"] != "TREKKER":
            return redirect(url_for("login"))

        trek = Trek.query.get(trek_id)

        if trek is None:
            return "Trek Not Found"

        if trek.status != "Open":
            return "Trek is Closed"

        if trek.available_slots <= 0:
            return "No Slots Available"

        existing_booking = Booking.query.filter_by(
            user_id=session["user_id"],
            trek_id=trek.id,
            status="Booked"
        ).first()

        if existing_booking:
            return "You Already Booked this Trek"

        booking = Booking(
            user_id=session["user_id"],
            trek_id=trek.id,
            status="Booked"
        )

        trek.available_slots -= 1

        db.session.add(booking)
        db.session.commit()

        return redirect(url_for("user_dashboard"))
    
    @app.route("/user/bookings")
    def my_bookings():
        if "user_id" not in session or session["role"] != "TREKKER":
            return redirect(url_for("login"))
        bookings = Booking.query.filter_by(user_id=session["user_id"]).all()
        return render_template("booked_treks.html",bookings=bookings)
    
    @app.route("/user/profile", methods=["GET", "POST"])
    def user_profile():
        if "user_id" not in session or session["role"] != "TREKKER":
            return redirect(url_for("login"))
        user = User.query.get(session["user_id"])
        if request.method == "POST":
            user.name = request.form["name"]
            user.phone = request.form["phone"]
            db.session.commit()
            return redirect(url_for("user_dashboard"))
        return render_template("user_profile.html",user=user)
from app import create_app, db
from app.models import User

app = create_app()


def create_admin():
    if not User.query.filter_by(email="admin@gmail.com").first():

        admin = User(
            name="Admin",
            email="admin@gmail.com",
            phone="9999999999",
            role="ADMIN",
            status="Approved"
        )

        admin.set_password("admin123")

        db.session.add(admin)
        db.session.commit()

        print("Admin created successfully!")

    else:
        print("Admin already exists!")


with app.app_context():
    db.create_all()
    create_admin()
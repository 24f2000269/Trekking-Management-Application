# Trek Management System

The **Trek Management System** is a Flask-based web application designed
to manage trekking activities efficiently. It provides separate modules
for **Administrators**, **Staff**, and **Trekkers**, allowing complete
management of treks, staff assignments, bookings, and participant
tracking through a role-based system.

## Features

### Admin Features

-   Create, View, Update, and Delete (CRUD) Treks
-   Approve, Block, and Delete Staff Accounts
-   Manage Trekker Accounts
-   Assign Staff to Treks
-   View Complete Booking History
-   Dashboard with statistics:
    -   Total Treks
    -   Total Staff
    -   Total Trekkers
    -   Total Bookings

### Staff Features

-   View Assigned Treks
-   Update Available Slots
-   Update Trek Status
-   View Trek Participants
-   Update Booking Status (Booked, Completed, Cancelled)
-   Update Personal Profile

### Trekker Features

-   Register and Login
-   Browse Available Treks
-   Search Treks by Name or Location
-   Filter Treks by Difficulty
-   Book Treks
-   View Booking History
-   Update Personal Profile

### General Features

-   Role-Based Authentication (Admin, Staff, Trekker)
-   Secure Password Hashing using Werkzeug
-   Duplicate Booking Prevention
-   Overbooking Prevention
-   Staff Approval Workflow
-   Trek Status Management
-   Responsive User Interface using HTML, CSS, and Jinja2 Templates

## Tech Stack

**Backend:** Flask (Python), SQLite

**Frontend:** HTML, CSS, Jinja2 Templates

**Database:** SQLite with Flask-SQLAlchemy ORM

**Libraries:** Flask, Flask-SQLAlchemy, Werkzeug Security

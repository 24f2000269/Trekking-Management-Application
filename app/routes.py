from flask import render_template

def register_routes(app):

    @app.route("/")
    def home():
        return "<h1>Welcome to Trekking Management Application</h1>"
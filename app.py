import os

from functools import wraps

from flask import Flask, redirect, render_template, request, session, url_for

from db import add_greeting, clear_greetings, delete_greeting, init_db, recent_greetings

app = Flask(__name__)
init_db()

app.secret_key = os.environ.get("SECRET_KEY", "dev-not-secure-change-me")


def _is_logged_in() -> bool:
    return bool(session.get("is_admin"))


def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not _is_logged_in():
            return redirect(url_for("login", next=request.path))
        return fn(*args, **kwargs)

    return wrapper


@app.route("/", methods=["GET", "POST"])
def index():
    greeting = "Hello, friend!"
    name = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name:
            greeting = f"Hello, {name}!"
            add_greeting(name, greeting)
        else:
            greeting = "Hello, friend!"

    history = recent_greetings(10)
    return render_template(
        "index.html",
        greeting=greeting,
        name=name,
        history=history,
    )


@app.route("/about", methods=["GET"])
def about():
    return render_template("about.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    next_url = request.args.get("next") or url_for("admin")

    if request.method == "POST":
        next_url = request.form.get("next") or next_url
        password = request.form.get("password", "")
        expected = os.environ.get("ADMIN_PASSWORD", "")

        if expected and password == expected:
            session["is_admin"] = True
            return redirect(next_url)

        error = "Incorrect password."

    return render_template("login.html", error=error, next_url=next_url)


@app.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("index"))


@app.route("/admin", methods=["GET"])
@admin_required
def admin():
    history = recent_greetings(50)
    return render_template("admin.html", history=history)


@app.route("/admin/delete/<int:greeting_id>", methods=["POST"])
@admin_required
def admin_delete(greeting_id: int):
    delete_greeting(greeting_id)
    return redirect(url_for("admin"))


@app.route("/admin/clear", methods=["POST"])
@admin_required
def admin_clear():
    clear_greetings()
    return redirect(url_for("admin"))


if __name__ == "__main__":
    # Use host 0.0.0.0 so phone on same Wi-Fi can access it.
    # Read PORT from environment for cloud deploy platforms.
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=True)

import os

from flask import Flask, render_template, request

from db import add_greeting, init_db, recent_greetings

app = Flask(__name__)
init_db()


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


if __name__ == "__main__":
    # Use host 0.0.0.0 so phone on same Wi-Fi can access it.
    # Read PORT from environment for cloud deploy platforms.
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=True)

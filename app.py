import os

from flask import Flask, render_template, request

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    greeting = "Hello, friend!"
    name = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name:
            greeting = f"Hello, {name}!"
        else:
            greeting = "Hello, friend!"

    return render_template("index.html", greeting=greeting, name=name)


@app.route("/about", methods=["GET"])
def about():
    return render_template("about.html")


if __name__ == "__main__":
    # Use host 0.0.0.0 so phone on same Wi-Fi can access it.
    # Read PORT from environment for cloud deploy platforms.
    port = int(os.environ.get("PORT", "5001"))
    app.run(host="0.0.0.0", port=port, debug=True)

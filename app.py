from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)

# Use absolute path for upload folder to avoid resolution issues
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


def get_db():
    conn = sqlite3.connect(os.path.join(BASE_DIR, "lost_found.db"))
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def home():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM items ORDER BY id DESC")
    items = cur.fetchall()
    conn.close()
    return render_template("index.html", items=items)


@app.route("/items")
def items():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM items")
    items = cur.fetchall()
    conn.close()
    return render_template("items.html", items=items)


@app.route("/report_lost", methods=["GET", "POST"])
def report_lost():
    if request.method == "POST":
        item_name = request.form["item_name"]
        description = request.form["description"]
        location = request.form["location"]
        date = request.form["date"]

        image = request.files.get("image")
        image_name = None
        if image and image.filename:
            image_name = secure_filename(image.filename)
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], image_name))

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """
        INSERT INTO items 
        (item_name,description,location,date,status,item_image)
        VALUES (?,?,?,?,?,?)
        """,
            (item_name, description, location, date, "Lost", image_name),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("home"))

    return render_template("report_lost.html")


@app.route("/report_found", methods=["GET", "POST"])
def report_found():
    if request.method == "POST":
        item_name = request.form["item_name"]
        description = request.form["description"]
        location = request.form["location"]
        date = request.form["date"]
        finder_name = request.form["finder_name"]
        finder_contact = request.form["finder_contact"]

        image = request.files.get("image")
        image_name = None
        if image and image.filename:
            image_name = secure_filename(image.filename)
            image.save(os.path.join(app.config["UPLOAD_FOLDER"], image_name))

        finder_photo = request.files.get("finder_photo")
        finder_photo_name = None
        if finder_photo and finder_photo.filename:
            finder_photo_name = secure_filename(finder_photo.filename)
            finder_photo.save(
                os.path.join(app.config["UPLOAD_FOLDER"], finder_photo_name)
            )

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """
        INSERT INTO items 
        (item_name,description,location,date,status,item_image,
        finder_name,finder_contact,finder_photo)
        VALUES (?,?,?,?,?,?,?,?,?)
        """,
            (
                item_name,
                description,
                location,
                date,
                "Found",
                image_name,
                finder_name,
                finder_contact,
                finder_photo_name,
            ),
        )
        conn.commit()
        conn.close()
        return redirect(url_for("home"))

    return render_template("report_found.html")


@app.route("/item/<int:item_id>")
def item_detail(item_id):
    db = get_db()
    item = db.execute("SELECT * FROM items WHERE id = ?", (item_id,)).fetchone()
    if item is None:
        return "Item not found", 404
    return render_template("item_detail.html", item=item)

if __name__ == "__main__":
    app.run(debug=True)
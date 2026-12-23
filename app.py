
from flask import Flask, request, redirect, render_template_string
import re

app = Flask(__name__)

# Temporary contact storage
contacts = []
next_id = 1

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Contact Manager</title>
    <style>
        body {
            font-family: Arial;
            background: #f2f4f8;
            margin: 40px;
        }
        .container {
            max-width: 750px;
            margin: auto;
            background: white;
            padding: 25px;
            border-radius: 12px;
        }
        input {
            padding: 10px;
            margin: 5px;
        }
        button {
            padding: 10px 15px;
            background: #2563eb;
            color: white;
            border: none;
            cursor: pointer;
            border-radius: 5px;
        }
        .delete {
            background: #dc2626;
        }
        .edit {
            background: #16a34a;
        }
        .contact {
            padding: 12px;
            border-bottom: 1px solid #ddd;
        }
        .message {
            color: red;
        }
    </style>
</head>
<body>

<div class="container">

<h1>Contact Manager</h1>

<h2>Add Contact</h2>

<form method="POST" action="/add">
    <input type="text" name="name"
           placeholder="Enter Name" required>

    <input type="text" name="phone"
           placeholder="Enter 10-digit Phone" required>

    <button type="submit">Add Contact</button>
</form>

<p class="message">{{ message }}</p>

<hr>

<h2>Search Contact</h2>

<form method="GET" action="/">
    <input type="text" name="search"
           placeholder="Search by name or phone"
           value="{{ search }}">

    <button type="submit">Search</button>
    <a href="/">Show All</a>
</form>

<hr>

<h2>Contact List</h2>

{% for contact in contacts %}

<div class="contact">

    <b>Name:</b> {{ contact.name }} <br>
    <b>Phone:</b> {{ contact.phone }} <br><br>

    <a href="/edit/{{ contact.id }}">
        <button class="edit">Edit</button>
    </a>

    <a href="/delete/{{ contact.id }}"
       onclick="return confirm('Delete this contact?')">
        <button class="delete">Delete</button>
    </a>

</div>

{% else %}
<p>No contacts found.</p>
{% endfor %}

</div>
</body>
</html>
"""

# Home page and search
@app.route("/")
def home():
    search = request.args.get("search", "").strip().lower()

    filtered = [
        c for c in contacts
        if search in c["name"].lower()
        or search in c["phone"]
    ]

    return render_template_string(
        HTML,
        contacts=filtered,
        search=search,
        message=""
    )


# Add contact
@app.route("/add", methods=["POST"])
def add_contact():
    global next_id

    name = request.form.get("name", "").strip()
    phone = request.form.get("phone", "").strip()

    if not name:
        return "Name cannot be empty"

    if not re.fullmatch(r"\d{10}", phone):
        return "Invalid phone number! Enter exactly 10 digits."

    contacts.append({
        "id": next_id,
        "name": name,
        "phone": phone
    })

    next_id += 1

    return redirect("/")


# Delete contact
@app.route("/delete/<int:contact_id>")
def delete_contact(contact_id):
    contacts[:] = [
        c for c in contacts
        if c["id"] != contact_id
    ]

    return redirect("/")


# Edit contact
@app.route("/edit/<int:contact_id>", methods=["GET", "POST"])
def edit_contact(contact_id):

    contact = next(
        (c for c in contacts if c["id"] == contact_id),
        None
    )

    if contact is None:
        return "Contact not found", 404

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()

        if not name:
            return "Name cannot be empty"

        if not re.fullmatch(r"\d{10}", phone):
            return "Invalid phone number! Enter exactly 10 digits."

        contact["name"] = name
        contact["phone"] = phone

        return redirect("/")

    return f"""
    <h2>Edit Contact</h2>

    <form method="POST">
        <input name="name" value="{contact['name']}" required>
        <input name="phone" value="{contact['phone']}" required>
        <button type="submit">Update Contact</button>
    </form>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)

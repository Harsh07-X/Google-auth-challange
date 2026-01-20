from flask import Flask, render_template, request, redirect, session
import firebase_admin
from firebase_admin import credentials, auth, firestore

app = Flask(__name__)
app.secret_key = "secret123"

cred = credentials.Certificate("firebase_config.json")
firebase_admin.initialize_app(cred)

db = firestore.client()

@app.route("/")
def login():
    return render_template("login.html")

@app.route("/login", methods=["POST"])
def google_login():
    id_token = request.form["idToken"]
    decoded_token = auth.verify_id_token(id_token)
    uid = decoded_token["uid"]
    email = decoded_token["email"]

    session["uid"] = uid
    session["email"] = email

    user_ref = db.collection("users").document(uid)
    user = user_ref.get()

    if user.exists:
        return redirect("/dashboard")
    else:
        return redirect("/profile")

@app.route("/profile", methods=["GET", "POST"])
def profile():
    if request.method == "POST":
        name = request.form["name"]
        phone = request.form["phone"]

        db.collection("users").document(session["uid"]).set({
            "name": name,
            "phone": phone,
            "email": session["email"]
        })
        return redirect("/dashboard")

    return render_template("profile.html")

@app.route("/dashboard")
def dashboard():
    user = db.collection("users").document(session["uid"]).get().to_dict()
    return render_template("dashboard.html", user=user)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)

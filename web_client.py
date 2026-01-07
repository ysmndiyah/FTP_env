from flask import Flask, render_template, request, redirect, session, send_file
import ftplib
import os

app = Flask(__name__)
app.secret_key = "ftp_secret_key"

FTP_HOST = "127.0.0.1"
FTP_PORT = 2122
DOWNLOAD_FOLDER = "downloads"

os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

def get_ftp():
    ftp = ftplib.FTP()
    ftp.connect(FTP_HOST, FTP_PORT)
    ftp.login(session["user"], session["pwd"])
    return ftp

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form["username"]
        pwd = request.form["password"]
        try:
            ftp = ftplib.FTP()
            ftp.connect(FTP_HOST, FTP_PORT)
            ftp.login(user, pwd)
            session["user"] = user
            session["pwd"] = pwd
            session["home"] = ftp.pwd()
            ftp.quit()
            return redirect("/dashboard")
        except:
            return render_template("login.html", error="Login gagal")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    ftp = get_ftp()
    pwd = ftp.pwd()
    files = []
    ftp.retrlines("NLST", files.append)
    ftp.quit()

    return render_template(
        "dashboard.html",
        user=session["user"],
        pwd=pwd,
        files=files,
        role=session["user"]   
    )


@app.route("/cd", methods=["POST"])
def cd():
    ftp = get_ftp()
    folder = request.form["folder"]
    try:
        ftp.cwd(folder)
    except:
        pass
    session["current"] = ftp.pwd()
    ftp.quit()
    return redirect("/dashboard")

@app.route("/home")
def home():
    ftp = get_ftp()
    ftp.cwd(session["home"])
    ftp.quit()
    return redirect("/dashboard")

@app.route("/download/<filename>")
def download(filename):
    ftp = get_ftp()
    local_path = os.path.join(DOWNLOAD_FOLDER, filename)
    with open(local_path, "wb") as f:
        ftp.retrbinary(f"RETR {filename}", f.write)
    ftp.quit()
    return send_file(local_path, as_attachment=True)

@app.route("/delete/<filename>")
def delete(filename):
    if "user" not in session:
        return redirect("/")

    if session["user"] != "admin":
        return redirect("/dashboard")

    try:
        ftp = get_ftp()

        # CEK: jangan hapus folder
        if filename.endswith("/"):
            ftp.quit()
            return redirect("/dashboard")

        ftp.delete(filename)
        ftp.quit()
    except Exception as e:
        print("DELETE ERROR:", e)

    return redirect("/dashboard")


@app.route("/upload", methods=["POST"])
def upload():
    ftp = get_ftp()
    file = request.files["file"]
    local_path = os.path.join(DOWNLOAD_FOLDER, file.filename)
    file.save(local_path)
    with open(local_path, "rb") as f:
        ftp.storbinary(f"STOR {file.filename}", f)
    ftp.quit()
    return redirect("/dashboard")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(debug=True)

"""SIKAMPUS backend - Flask REST API. Data disimpan di dict/list (tanpa database)."""
import os
import uuid
from datetime import date
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

DB = {
    "organizations": [
        {"id": 1, "name": "BEM", "description": "Badan Eksekutif Mahasiswa", "contact": "bem@kampus.ac.id"},
        {"id": 2, "name": "HIMA TI", "description": "Himpunan Mahasiswa TI", "contact": "hima@kampus.ac.id"},
        {"id": 3, "name": "UKM Peduli", "description": "Kegiatan sosial", "contact": "peduli@kampus.ac.id"}],
    "events": [
        {"id": 1, "title": "Seminar Nasional", "description": "Seminar teknologi untuk mahasiswa.", "date": "2026-12-05", "location": "Aula Utama", "quota": 100, "organization_id": 1},
        {"id": 2, "title": "Lomba Futsal", "description": "Turnamen antar jurusan.", "date": "2026-12-12", "location": "Lapangan", "quota": 16, "organization_id": 2},
        {"id": 3, "title": "Bakti Sosial", "description": "Pengabdian di desa binaan.", "date": "2026-12-20", "location": "Desa Binaan", "quota": 30, "organization_id": 3}],
    "students": [
        {"id": 1, "name": "Budi", "nim": "2211001", "email": "budi@mail.com", "major": "Informatika"},
        {"id": 2, "name": "Sari", "nim": "2211002", "email": "sari@mail.com", "major": "Sistem Informasi"}],
    "registrations": [
        {"id": 1, "student_id": 1, "event_id": 1, "registered_at": "2026-11-16", "status": "pending"},
        {"id": 2, "student_id": 2, "event_id": 1, "registered_at": "2026-11-16", "status": "approved"}],
}
USERS = [{
    "id": 1,
    "name": "Admin",
    "email": os.environ["ADMIN_EMAIL"],
    "password": os.environ["ADMIN_PASSWORD"],
    "role": "admin",
    "student_id": None
}]
TOKENS, ACTIVITY = {}, []
CRUD = {"organizations": ("name",), "events": ("title", "date", "quota"), "students": ("name", "nim")}


def err(msg, code=400):
    return jsonify({"error": msg}), code


def user():
    return TOKENS.get(request.headers.get("Authorization", "").replace("Bearer ", ""))


def log(u, text):
    ACTIVITY.insert(0, {"user_id": u["id"], "time": date.today().isoformat(), "activity": text})


def find(coll, _id):
    return next((x for x in DB[coll] if x["id"] == _id), None)


def next_id(coll):
    return max([x["id"] for x in DB[coll]], default=0) + 1


def remaining(ev):
    used = sum(1 for r in DB["registrations"] if r["event_id"] == ev["id"] and r["status"] == "approved")
    return ev["quota"] - used


def view_event(ev):
    org = find("organizations", ev["organization_id"])
    return {**ev, "organization": org["name"] if org else "-", "remaining": remaining(ev)}


# ---------- Auth ----------
@app.post("/api/auth/register")
def register():
    d = request.json or {}
    if not all(d.get(k) for k in ("name", "email", "password")):
        return err("Nama, email, dan kata sandi wajib diisi")
    if d.get("password") != d.get("confirm", d.get("password")):
        return err("Konfirmasi kata sandi tidak sama")
    if any(u["email"] == d["email"] for u in USERS):
        return err("Email sudah terdaftar", 409)
    sid = next_id("students")
    DB["students"].append({"id": sid, "name": d["name"], "nim": d.get("nim", "-"), "email": d["email"], "major": d.get("major", "-")})
    u = {"id": len(USERS) + 1, "name": d["name"], "email": d["email"], "password": d["password"], "role": "student", "student_id": sid}
    USERS.append(u)
    log(u, "Membuat akun")
    return jsonify({"message": "Akun dibuat"}), 201


@app.post("/api/auth/login")
def login():
    d = request.json or {}
    u = next((x for x in USERS if x["email"] == d.get("email") and x["password"] == d.get("password")), None)
    if not u:
        return err("Email atau kata sandi salah", 401)
    t = uuid.uuid4().hex
    TOKENS[t] = u
    log(u, "Masuk ke akun")
    return jsonify({"token": t, "user": {k: u[k] for k in ("id", "name", "email", "role", "student_id")}})


@app.get("/api/me/dashboard")
def dashboard():
    u = user()
    if not u:
        return err("Belum login", 401)
    mine = [a for a in ACTIVITY if a["user_id"] == u["id"]][:10]
    return jsonify({"user": {k: u[k] for k in ("name", "email", "role")}, "activities": mine,
                    "stats": {k: len(v) for k, v in DB.items()}})


# ---------- Generic CRUD ----------
@app.get("/api/<coll>")
def list_items(coll):
    if coll not in CRUD:
        return err("Tidak ditemukan", 404)
    items = DB[coll]
    if coll == "events":
        q, org = request.args.get("q", "").lower(), request.args.get("org")
        items = [view_event(e) for e in items if q in e["title"].lower() and (not org or str(e["organization_id"]) == org)]
    return jsonify(items)


@app.post("/api/<coll>")
def create_item(coll):
    u = user()
    if coll not in CRUD:
        return err("Tidak ditemukan", 404)
    if not u or u["role"] == "student":
        return err("Tidak punya akses", 403)
    d = request.json or {}
    if not all(d.get(k) for k in CRUD[coll]):
        return err("Field wajib: " + ", ".join(CRUD[coll]))
    item = {**d, "id": next_id(coll)}
    DB[coll].append(item)
    log(u, f"Menambah {coll}: {d.get(CRUD[coll][0])}")
    return jsonify(item), 201


@app.route("/api/<coll>/<int:_id>", methods=["GET", "PUT", "DELETE"])
def one_item(coll, _id):
    u = user()
    item = find(coll, _id) if coll in CRUD else None
    if not item:
        return err("Data tidak ditemukan", 404)
    if request.method == "GET":
        return jsonify(view_event(item) if coll == "events" else item)
    if not u or u["role"] == "student":
        return err("Tidak punya akses", 403)
    if request.method == "PUT":
        item.update({k: v for k, v in (request.json or {}).items() if k != "id"})
        log(u, f"Mengubah {coll} #{_id}")
        return jsonify(item)
    DB[coll].remove(item)
    log(u, f"Menghapus {coll} #{_id}")
    return jsonify({"message": "Dihapus"})


# ---------- Registrations (multi-entity features) ----------
@app.post("/api/registrations")
def register_event():
    u = user()
    if not u:
        return err("Belum login", 401)
    d = request.json or {}
    sid = u["student_id"] if u["role"] == "student" else d.get("student_id")
    st, ev = find("students", sid), find("events", d.get("event_id"))
    if not st or not ev:
        return err("Mahasiswa atau kegiatan tidak ditemukan", 404)
    if any(r["student_id"] == sid and r["event_id"] == ev["id"] for r in DB["registrations"]):
        return err("Sudah terdaftar di kegiatan ini", 409)
    if remaining(ev) <= 0:
        return err("Kuota penuh", 409)
    reg = {"id": next_id("registrations"), "student_id": sid, "event_id": ev["id"], "registered_at": date.today().isoformat(), "status": "pending"}
    DB["registrations"].append(reg)
    log(u, f"Mendaftar ke {ev['title']}")
    return jsonify(reg), 201


@app.get("/api/registrations")
def list_regs():
    out = []
    for r in DB["registrations"]:
        st, ev = find("students", r["student_id"]), find("events", r["event_id"])
        out.append({**r, "student": st["name"] if st else "-", "nim": st["nim"] if st else "-", "event": ev["title"] if ev else "-"})
    return jsonify(out)


@app.patch("/api/registrations/<int:_id>")
def set_status(_id):
    u, reg = user(), find("registrations", _id)
    if not u or u["role"] == "student":
        return err("Tidak punya akses", 403)
    if not reg:
        return err("Pendaftaran tidak ditemukan", 404)
    status = (request.json or {}).get("status")
    if status not in ("approved", "rejected", "pending"):
        return err("Status tidak valid")
    ev = find("events", reg["event_id"])
    if status == "approved" and reg["status"] != "approved" and remaining(ev) <= 0:
        return err("Kuota penuh", 409)
    reg["status"] = status
    log(u, f"Pendaftaran #{_id} menjadi {status}")
    return jsonify(reg)


@app.delete("/api/registrations/<int:_id>")
def cancel_reg(_id):
    u, reg = user(), find("registrations", _id)
    if not u:
        return err("Belum login", 401)
    if not reg:
        return err("Pendaftaran tidak ditemukan", 404)
    if u["role"] == "student" and reg["student_id"] != u["student_id"]:
        return err("Tidak punya akses", 403)
    DB["registrations"].remove(reg)
    log(u, f"Membatalkan pendaftaran #{_id}")
    return jsonify({"message": "Dibatalkan"})


@app.get("/api/events/<int:_id>/participants")
def participants(_id):
    return jsonify([r for r in list_regs().json if r["event_id"] == _id])


@app.get("/api/students/<int:_id>/history")
def history(_id):
    return jsonify([r for r in list_regs().json if r["student_id"] == _id])


@app.get("/api/organizations/<int:_id>/events")
def org_events(_id):
    return jsonify([view_event(e) for e in DB["events"] if e["organization_id"] == _id])


if __name__ == "__main__":
    app.run(
        port=int(os.environ["APP_PORT"]),
        debug=os.environ["APP_DEBUG"].lower() == "true"
    )

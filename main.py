from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
from datetime import datetime
from pathlib import Path
from contextlib import asynccontextmanager
import httpx
import csv
import io
import uvicorn

from database import Database, init_db
from configurations import config

OPENROUTER_API_KEY = config.OPENROUTER_API_KEY
OPENROUTER_MODEL   = config.OPENROUTER_MODEL
OPENROUTER_URL     = config.OPENROUTER_URL

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title=config.APP_NAME, lifespan=lifespan)
app.add_middleware(SessionMiddleware, secret_key=config.SECRET_KEY)
BASE_DIR = Path(__file__).resolve().parent
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

db = Database()


def time_ago(dt: datetime) -> str:
    if dt is None:
        return "unknown"
    diff = datetime.utcnow() - dt
    total_seconds = int(diff.total_seconds())
    if total_seconds < 60:
        return f"{total_seconds} secs ago"
    if total_seconds < 3600:
        return f"{total_seconds // 60} mins ago"
    if total_seconds < 86400:
        return f"{total_seconds // 3600} hours ago"
    return f"{diff.days} days ago"


templates.env.filters["time_ago"] = time_ago


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    home_testimonials = db.get_home_testimonials()
    return templates.TemplateResponse("home.html", {"request": request, "testimonials": home_testimonials})


@app.get("/events", response_class=HTMLResponse)
async def events(request: Request, reg_success: bool = False, reg_error: str = None):
    return templates.TemplateResponse("events.html", {"request": request, "reg_success": reg_success, "reg_error": reg_error})


@app.get("/speakers", response_class=HTMLResponse)
async def speakers(request: Request):
    return templates.TemplateResponse("speakers.html", {"request": request})


@app.post("/events/register", response_class=HTMLResponse)
async def events_register(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(""),
    company: str = Form(""),
    ticket_type: str = Form("General"),
    notes: str = Form(""),
):
    try:
        db.add_registration(name, email, phone, company, ticket_type, notes)
        return RedirectResponse(url="/events?reg_success=True#register", status_code=303)
    except Exception:
        return RedirectResponse(url="/events?reg_success=False&reg_error=Registration+failed#register", status_code=303)


@app.get("/product", response_class=HTMLResponse)
async def product(request: Request):
    return templates.TemplateResponse("product.html", {"request": request})


@app.get("/contact", response_class=HTMLResponse)
async def contact_get(request: Request):
    return templates.TemplateResponse("contact.html", {"request": request, "success": False, "error": None})


@app.post("/contact", response_class=HTMLResponse)
async def contact_post(
    request: Request,
    name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(""),
    company: str = Form(""),
    country: str = Form("United States"),
    job_title: str = Form(""),
    job_details: str = Form(""),
):
    try:
        db.add_submission(name, email, phone, company, country, job_title, job_details)
        return templates.TemplateResponse(
            "contact.html", {"request": request, "success": True, "error": None}
        )
    except Exception:
        return templates.TemplateResponse(
            "contact.html",
            {"request": request, "success": False, "error": "Submission failed. Please try again."},
        )


@app.get("/blog", response_class=HTMLResponse)
async def blog(request: Request):
    return templates.TemplateResponse("blog.html", {"request": request})


@app.get("/testimonials", response_class=HTMLResponse)
async def testimonials(request: Request, page: int = 1):
    per_page = 6
    total_testimonials = db.count_testimonials()
    total_pages = max((total_testimonials + per_page - 1) // per_page, 1)
    page = max(1, min(page, total_pages))
    reviews = db.get_testimonials(page=page, per_page=per_page)
    return templates.TemplateResponse(
        "testimonials.html",
        {
            "request": request,
            "reviews": reviews,
            "current_page": page,
            "total_pages": total_pages,
            "total_testimonials": total_testimonials,
            "success": False,
            "error": None,
        },
    )


@app.post("/testimonials", response_class=HTMLResponse)
async def testimonials_post(
    request: Request,
    name: str = Form(...),
    company: str = Form(""),
    role: str = Form(""),
    rating: int = Form(5),
    title: str = Form(...),
    review: str = Form(...),
):
    try:
        rating = max(1, min(int(rating), 5))
        db.add_testimonial(name, company, role, rating, title, review)
        total_testimonials = db.count_testimonials()
        total_pages = max((total_testimonials + 6 - 1) // 6, 1)
        reviews = db.get_testimonials(page=1, per_page=6)
        return templates.TemplateResponse(
            "testimonials.html",
            {
                "request": request,
                "reviews": reviews,
                "current_page": 1,
                "total_pages": total_pages,
                "total_testimonials": total_testimonials,
                "success": True,
                "error": None,
            },
        )
    except Exception:
        total_testimonials = db.count_testimonials()
        total_pages = max((total_testimonials + 6 - 1) // 6, 1)
        reviews = db.get_testimonials(page=1, per_page=6)
        return templates.TemplateResponse(
            "testimonials.html",
            {
                "request": request,
                "reviews": reviews,
                "current_page": 1,
                "total_pages": total_pages,
                "total_testimonials": total_testimonials,
                "success": False,
                "error": "Review submission failed. Please try again.",
            },
        )


@app.get("/admin/login", response_class=HTMLResponse)
async def admin_login_get(request: Request):
    if request.session.get("admin_logged_in"):
        return RedirectResponse("/admin/dashboard", status_code=302)
    return templates.TemplateResponse("admin_login.html", {"request": request, "error": None})


@app.post("/admin/login", response_class=HTMLResponse)
async def admin_login_post(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
):
    admin = db.get_admin_by_username(username)
    if admin and db.verify_password(password, admin.password_hash):
        request.session["admin_logged_in"] = True
        request.session["admin_username"] = admin.username
        request.session["admin_id"] = admin.id
        return RedirectResponse("/admin/dashboard", status_code=302)
    return templates.TemplateResponse(
        "admin_login.html",
        {"request": request, "error": "Invalid credentials. Access denied."},
    )


@app.get("/admin/logout")
async def admin_logout(request: Request):
    request.session.clear()
    return RedirectResponse("/admin/login", status_code=302)


@app.get("/admin/dashboard", response_class=HTMLResponse)
async def admin_dashboard(request: Request):
    if not request.session.get("admin_logged_in"):
        return RedirectResponse("/admin/login", status_code=302)
    submissions = db.get_submissions()
    registrations = db.get_registrations()
    admins = db.get_admins()
    stats = db.get_stats()
    monthly = db.get_monthly_counts()
    return templates.TemplateResponse(
        "admin_dashboard.html",
        {
            "request": request,
            "submissions": submissions,
            "registrations": registrations,
            "admins": admins,
            "stats": stats,
            "monthly": monthly,
            "current_admin": request.session.get("admin_username")
        },
    )


@app.post("/admin/manage/add")
async def add_admin(request: Request):
    if not request.session.get("admin_logged_in"):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    body = await request.json()
    username = body.get("username")
    password = body.get("password")
    if not username or not password:
        return JSONResponse({"error": "Username and password required"}, status_code=400)
    
    if db.get_admin_by_username(username):
        return JSONResponse({"error": "Username already exists"}, status_code=400)
    
    db.add_admin(username, password)
    return JSONResponse({"ok": True})


@app.post("/admin/manage/password")
async def change_password(request: Request):
    if not request.session.get("admin_logged_in"):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    body = await request.json()
    admin_id = body.get("admin_id")
    new_password = body.get("new_password")
    if not admin_id or not new_password:
        return JSONResponse({"error": "Admin ID and new password required"}, status_code=400)
    
    ok = db.update_admin_password(admin_id, new_password)
    if not ok:
        return JSONResponse({"error": "Admin not found"}, status_code=404)
    return JSONResponse({"ok": True})


@app.delete("/admin/manage/{admin_id}")
async def delete_admin(admin_id: int, request: Request):
    if not request.session.get("admin_logged_in"):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    
    # Prevent deleting self if it's the only admin
    admins = db.get_admins()
    if len(admins) <= 1:
        return JSONResponse({"error": "Cannot delete the last admin"}, status_code=400)
    
    if admin_id == request.session.get("admin_id"):
        return JSONResponse({"error": "Cannot delete yourself"}, status_code=400)

    ok = db.delete_admin(admin_id)
    if not ok:
        return JSONResponse({"error": "Admin not found"}, status_code=404)
    return JSONResponse({"ok": True})


@app.get("/admin/registrations", response_class=HTMLResponse)
async def admin_registrations(request: Request):
    if not request.session.get("admin_logged_in"):
        return RedirectResponse("/admin/login", status_code=302)
    registrations = db.get_registrations()
    stats = db.get_stats()
    return templates.TemplateResponse(
        "admin_registrations.html",
        {"request": request, "registrations": registrations, "stats": stats},
    )


@app.post("/admin/leads/{lead_id}/reply")
async def reply_lead(lead_id: int, request: Request):
    if not request.session.get("admin_logged_in"):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    body = await request.json()
    reply_text = body.get("reply_text")
    if not reply_text:
        return JSONResponse({"error": "Reply text is required"}, status_code=400)
    
    ok = db.add_reply(lead_id, reply_text)
    if not ok:
        return JSONResponse({"error": "Lead not found"}, status_code=404)
    return JSONResponse({"ok": True})


@app.delete("/admin/leads/{lead_id}")
async def delete_lead(lead_id: int, request: Request):
    if not request.session.get("admin_logged_in"):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    ok = db.delete_submission(lead_id)
    if not ok:
        return JSONResponse({"error": "Not found"}, status_code=404)
    return JSONResponse({"ok": True})


@app.post("/admin/leads/{lead_id}/toggle")
async def toggle_lead_status(lead_id: int, request: Request):
    if not request.session.get("admin_logged_in"):
        return JSONResponse({"error": "Unauthorized"}, status_code=401)
    new_status = db.toggle_status(lead_id)
    if new_status == "NOT_FOUND":
        return JSONResponse({"error": "Not found"}, status_code=404)
    return JSONResponse({"status": new_status})


@app.get("/admin/export/csv")
async def export_csv(request: Request):
    if not request.session.get("admin_logged_in"):
        return RedirectResponse("/admin/login", status_code=302)
    submissions = db.get_submissions()
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["ID", "Name", "Email", "Phone", "Company", "Country",
                     "Job Title", "Enquiry", "Submitted At", "Status"])
    for s in submissions:
        writer.writerow([
            s.id, s.name, s.email, s.phone or "", s.company or "",
            s.country or "", s.job_title or "", s.job_details or "",
            s.submitted_at.strftime("%Y-%m-%d %H:%M UTC"), s.status,
        ])
    buf.seek(0)
    return StreamingResponse(
        iter([buf.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=alinsight_leads.csv"},
    )


@app.post("/api/chat")
async def chat_endpoint(request: Request):
    body = await request.json()
    messages = body.get("messages", [])

    if not messages:
        return JSONResponse({"error": "No messages provided"}, status_code=400)

    try:
        async with httpx.AsyncClient(timeout=40.0) as client:
            resp = await client.post(
                OPENROUTER_URL,
                headers={
                    "Authorization": f"Bearer {OPENROUTER_API_KEY}",
                    "Content-Type": "application/json",
                    "HTTP-Referer": str(request.base_url),
                    "X-Title": "AI-Solution ALINSIGHT",
                },
                json={
                    "model": OPENROUTER_MODEL,
                    "messages": messages,
                },
            )
        if resp.status_code != 200:
            print(f"[OpenRouter] HTTP {resp.status_code}: {resp.text}")
            return JSONResponse({"error": f"OpenRouter returned {resp.status_code}: {resp.text}"}, status_code=502)
        data = resp.json()
        if "error" in data:
            print(f"[OpenRouter] API error: {data['error']}")
            return JSONResponse({"error": data["error"]}, status_code=502)
        msg = data["choices"][0]["message"]
        content = msg.get("content") or ""
        if not content:
            content = "I'm unable to respond right now."
        return JSONResponse({"content": content})
    except Exception as exc:
        print(f"[OpenRouter] Exception: {exc}")
        return JSONResponse({"error": str(exc)}, status_code=502)


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

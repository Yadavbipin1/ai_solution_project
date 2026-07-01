import os
import pytest
import pytest_asyncio
from unittest.mock import patch, MagicMock

# Configure environment before imports
os.environ["DATABASE_URL"] = "sqlite:///:memory:"
os.environ["SECRET_KEY"] = "test-secret-key-1234567890"

import httpx
from main import app, db
from database import init_db, ContactSubmission, Testimonial, SessionLocal

@pytest.fixture(scope="module", autouse=True)
def setup_db():
    # Initialise database in-memory
    init_db()
    yield

@pytest_asyncio.fixture
async def client():
    # Reset submissions in database for each test to keep them isolated
    session = SessionLocal()
    try:
        session.query(ContactSubmission).delete()
        session.commit()
    finally:
        session.close()
    
    # Use httpx.AsyncClient with ASGITransport
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://testserver") as c:
        yield c

# Make all tests run under pytest-asyncio
pytestmark = pytest.mark.asyncio

async def test_home_page(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "AI-Solution" in response.text
    assert "ALINSIGHT" in response.text
    assert "Core Capabilities" in response.text

async def test_events_page(client):
    response = await client.get("/events")
    assert response.status_code == 200
    assert "OCTOBER 24" in response.text or "October 24" in response.text or "OCTOBER 24–26" in response.text
    assert "Day 01 Logic Foundation" in response.text or "Day 01" in response.text
    assert "Dr. Aris Thorne" in response.text

async def test_product_page(client):
    response = await client.get("/product")
    assert response.status_code == 200
    assert "Dynamic Scaling" in response.text
    assert "STANDARD" in response.text
    assert "$99" in response.text
    assert "Latency Response" in response.text

async def test_contact_page_get(client):
    response = await client.get("/contact")
    assert response.status_code == 200
    assert "Browse Documentation" in response.text
    assert "SEND MESSAGE" in response.text

async def test_contact_page_post_success(client):
    # Form data to POST
    form_data = {
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "+1 (555) 000-0000",
        "company": "Acme Corp",
        "country": "United States",
        "job_title": "Systems Administrator",
        "job_details": "We need help scaling our system processes."
    }
    response = await client.post("/contact", data=form_data)
    assert response.status_code == 200
    assert "Submission failed" not in response.text
    
    # Check if database contains the record
    submissions = db.get_submissions()
    assert len(submissions) == 1
    assert submissions[0].name == "Jane Doe"
    assert submissions[0].email == "jane@example.com"
    assert submissions[0].company == "Acme Corp"
    assert submissions[0].status == "ACTIVE"

async def test_contact_page_post_validation_error(client):
    # Missing required field 'name'
    form_data = {
        "email": "jane@example.com",
    }
    response = await client.post("/contact", data=form_data)
    # FastAPI returns 422 Unprocessable Entity for missing required fields
    assert response.status_code == 422

async def test_blog_page(client):
    response = await client.get("/blog")
    assert response.status_code == 200
    assert "Sarah Chen" in response.text
    assert "Zero-Trust Architecture" in response.text

async def test_testimonials_page_get(client):
    response = await client.get("/testimonials")
    assert response.status_code == 200
    assert "Testimonials & Reviews" in response.text
    assert "Leave Us a Review" in response.text
    assert "A practical platform that delivered fast" in response.text

async def test_testimonials_page_pagination(client):
    response = await client.get("/testimonials?page=2")
    assert response.status_code == 200
    assert "Testimonials & Reviews" in response.text
    assert "A practical platform that delivered fast" not in response.text

async def test_testimonials_page_post_success(client):
    form_data = {
        "name": "Jordan Lee",
        "company": "Orbit Systems",
        "role": "Plant Supervisor",
        "rating": "5",
        "title": "Strong rollout and easy to adopt",
        "review": "Our team found the review process simple and the value visible very quickly."
    }
    response = await client.post("/testimonials", data=form_data)
    assert response.status_code == 200
    assert "Review submitted successfully" in response.text

    reviews = db.get_testimonials(page=1, per_page=20)
    assert any(review.name == "Jordan Lee" for review in reviews)

async def test_admin_login_page_get(client):
    response = await client.get("/admin/login")
    assert response.status_code == 200
    assert "System Management Login" in response.text or "SYSTEM MANAGEMENT LOGIN" in response.text

async def test_admin_login_success(client):
    form_data = {
        "username": "admin",
        "password": "admin123"
    }
    response_no_redirect = await client.post("/admin/login", data=form_data, follow_redirects=False)
    assert response_no_redirect.status_code == 302
    assert response_no_redirect.headers["location"] == "/admin/dashboard"

async def test_admin_login_failure(client):
    form_data = {
        "username": "admin",
        "password": "wrongpassword"
    }
    response = await client.post("/admin/login", data=form_data, follow_redirects=False)
    assert response.status_code == 200
    assert "Invalid credentials" in response.text

async def test_admin_dashboard_unauthorized(client):
    # Attempt to access dashboard without logging in
    response = await client.get("/admin/dashboard", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == "/admin/login"

async def test_admin_dashboard_authorized(client):
    # Log in first
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    
    # Submit a lead to display
    db.add_submission("Test User", "test@test.com", "", "Test Co", "United Kingdom", "Tester", "Need testing.")
    
    response = await client.get("/admin/dashboard")
    assert response.status_code == 200
    assert "System Dashboard" in response.text
    assert "Test User" in response.text
    assert "test@test.com" in response.text
    assert "Test Co" in response.text

async def test_admin_leads_toggle_status(client):
    # Log in
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    
    # Add submission
    lead = db.add_submission("Toggle User", "toggle@test.com", "", "Co", "US", "Mgr", "Inquiry")
    assert lead.status == "ACTIVE"
    
    # Toggle status (POST to toggle)
    response = await client.post(f"/admin/leads/{lead.id}/toggle")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "INACTIVE"
    
    # Verify in DB
    subs = db.get_submissions()
    assert subs[0].status == "INACTIVE"
    
    # Toggle back
    response = await client.post(f"/admin/leads/{lead.id}/toggle")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ACTIVE"

async def test_admin_leads_toggle_unauthorized(client):
    response = await client.post("/admin/leads/1/toggle")
    assert response.status_code == 401
    assert response.json() == {"error": "Unauthorized"}

async def test_admin_leads_delete(client):
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    lead = db.add_submission("Delete User", "delete@test.com", "", "Co", "US", "Mgr", "Inquiry")
    
    # Delete
    response = await client.delete(f"/admin/leads/{lead.id}")
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    
    # Verify not in DB
    subs = db.get_submissions()
    assert len(subs) == 0

async def test_admin_leads_reply(client):
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    lead = db.add_submission("Reply User", "reply@test.com", "", "Co", "US", "Mgr", "Inquiry")
    
    # Reply
    response = await client.post(
        f"/admin/leads/{lead.id}/reply",
        json={"reply_text": "Thank you for your inquiry."}
    )
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    
    # Verify in DB
    subs = db.get_submissions()
    assert subs[0].reply_text == "Thank you for your inquiry."
    assert subs[0].replied_at is not None

async def test_admin_manage_add_admin(client):
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    
    response = await client.post(
        "/admin/manage/add",
        json={"username": "newadmin", "password": "password123"}
    )
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    
    # Verify in DB
    admin = db.get_admin_by_username("newadmin")
    assert admin is not None
    assert db.verify_password("password123", admin.password_hash)

async def test_admin_manage_change_password(client):
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    
    # Add another admin to change its password
    new_admin = db.add_admin("targetadmin", "oldpass")
    
    response = await client.post(
        "/admin/manage/password",
        json={"admin_id": new_admin.id, "new_password": "newpassword456"}
    )
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    
    # Verify in DB
    admin = db.get_admin_by_username("targetadmin")
    assert db.verify_password("newpassword456", admin.password_hash)

async def test_admin_manage_delete_admin(client):
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    
    # Add admin to delete
    to_delete = db.add_admin("todelete", "pass")
    
    response = await client.delete(f"/admin/manage/{to_delete.id}")
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    
    # Verify deleted
    assert db.get_admin_by_username("todelete") is None

async def test_admin_leads_reply_unauthorized(client):
    response = await client.post("/admin/leads/1/reply", json={"reply_text": "text"})
    assert response.status_code == 401
    assert response.json() == {"error": "Unauthorized"}

async def test_admin_leads_delete_unauthorized(client):
    response = await client.delete("/admin/leads/1")
    assert response.status_code == 401
    assert response.json() == {"error": "Unauthorized"}

async def test_admin_leads_export_csv_unauthorized(client):
    response = await client.get("/admin/export/csv", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == "/admin/login"

async def test_admin_leads_export_csv_authorized(client):
    await client.post("/admin/login", data={"username": "admin", "password": "admin123"})
    db.add_submission("CSV User", "csv@test.com", "123", "CSV Co", "Canada", "CSV Analyst", "CSV Inquiry")
    
    response = await client.get("/admin/export/csv")
    assert response.status_code == 200
    assert response.headers["content-type"] == "text/csv; charset=utf-8"
    assert "CSV User" in response.text
    assert "csv@test.com" in response.text
    assert "CSV Co" in response.text

async def test_api_chat_success(client):
    # Mocking httpx.AsyncClient.post requests to OpenRouter specifically, leaving local requests alone.
    original_post = httpx.AsyncClient.post
    
    async def mock_post(self, url, *args, **kwargs):
        if "openrouter.ai" in str(url):
            mock_resp = MagicMock()
            mock_resp.status_code = 200
            mock_resp.json.return_value = {
                "choices": [
                    {
                        "message": {
                            "role": "assistant",
                            "content": "This is a mock response from OpenRouter."
                        }
                    }
                ]
            }
            return mock_resp
        return await original_post(self, url, *args, **kwargs)
        
    with patch("httpx.AsyncClient.post", mock_post):
        response = await client.post(
            "/api/chat",
            json={"messages": [{"role": "user", "content": "Hello!"}]}
        )
        assert response.status_code == 200
        assert response.json() == {"content": "This is a mock response from OpenRouter."}

async def test_api_chat_empty_messages(client):
    response = await client.post("/api/chat", json={"messages": []})
    assert response.status_code == 400
    assert response.json() == {"error": "No messages provided"}

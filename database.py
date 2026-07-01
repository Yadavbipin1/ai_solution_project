from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime, timedelta
from passlib.context import CryptContext
from configurations import config

pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")

engine = create_engine(config.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class ContactSubmission(Base):
    __tablename__ = "contact_submissions"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), nullable=False)
    phone = Column(String(50))
    company = Column(String(120))
    country = Column(String(80))
    job_title = Column(String(120))
    job_details = Column(Text)
    submitted_at = Column(DateTime, default=datetime.utcnow)
    status = Column(String(20), default="ACTIVE")
    reply_text = Column(Text)
    replied_at = Column(DateTime)


class Testimonial(Base):
    __tablename__ = "testimonials"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    company = Column(String(120))
    role = Column(String(120))
    rating = Column(Integer, default=5)
    title = Column(String(160), nullable=False)
    review = Column(Text, nullable=False)
    submitted_at = Column(DateTime, default=datetime.utcnow)


class EventRegistration(Base):
    __tablename__ = "event_registrations"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    email = Column(String(200), nullable=False)
    phone = Column(String(50))
    company = Column(String(120))
    ticket_type = Column(String(50), default="General")
    notes = Column(Text)
    submitted_at = Column(DateTime, default=datetime.utcnow)


class Admin(Base):
    __tablename__ = "admins"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    password_hash = Column(String(128), nullable=False)
    is_active = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(ContactSubmission).count() == 0:
            now = datetime.utcnow()
            seeds = [
                ContactSubmission(
                    name="James Hartwell", email="j.hartwell@siemens-energy.com",
                    phone="+49 89 636 00", company="Siemens Energy AG",
                    country="Germany", job_title="Head of Digital Operations",
                    job_details="We are evaluating AI-driven predictive maintenance platforms for our combined-cycle gas turbine fleet in Bavaria. Looking for a vendor with proven IIoT integration and sub-5ms latency anomaly detection.",
                    submitted_at=now - timedelta(minutes=18), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Priya Nair", email="priya.nair@tatasteel.com",
                    phone="+91 22 6665 0000", company="Tata Steel",
                    country="India", job_title="VP of Manufacturing Technology",
                    job_details="Interested in real-time operational intelligence for our Jamshedpur blast furnace operations. Throughput optimisation and energy efficiency are top priorities for FY25.",
                    submitted_at=now - timedelta(hours=3), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Oliver Braun", email="o.braun@basf-industrial.de",
                    phone="+49 621 600", company="BASF SE",
                    country="Germany", job_title="Senior Process Automation Engineer",
                    job_details="Exploring zero-trust cybersecurity and AI anomaly detection for our Ludwigshafen chemical processing lines. Need compliance with IEC 62443.",
                    submitted_at=now - timedelta(hours=7), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Mei-Ling Chen", email="ml.chen@foxconn.com",
                    phone="+886 2 2268 3466", company="Foxconn Industrial Internet",
                    country="Taiwan", job_title="Director of Smart Manufacturing",
                    job_details="Seeking an AI platform capable of handling 500k+ sensor streams across our Shenzhen assembly lines. We need edge inference with <10ms response time for robotic quality control.",
                    submitted_at=now - timedelta(hours=14), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Khalid Al-Rashid", email="k.alrashid@aramco.com",
                    phone="+966 13 872 0000", company="Saudi Aramco",
                    country="Saudi Arabia", job_title="Chief Engineer  AI & Automation",
                    job_details="Interested in ALINSIGHT for upstream oil and gas asset health management. Primary use-case is compressor station predictive maintenance across the Eastern Province.",
                    submitted_at=now - timedelta(days=1), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Sarah Mitchell", email="s.mitchell@nationalgrid.co.uk",
                    phone="+44 20 7004 3000", company="National Grid plc",
                    country="United Kingdom", job_title="Head of Grid Innovation",
                    job_details="Looking for AI energy grid optimisation to reduce curtailment on our UK transmission network. Interested in demand forecasting and automated load-balancing capabilities.",
                    submitted_at=now - timedelta(days=1, hours=4), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Carlos Mendez", email="c.mendez@pemex.com",
                    phone="+52 55 1944 2500", company="Pemex Exploration",
                    country="Mexico", job_title="Digital Transformation Lead",
                    job_details="Evaluating AI platforms for real-time monitoring of offshore drilling rigs in the Gulf of Mexico. Key metric: unplanned downtime reduction from current 14% to under 5%.",
                    submitted_at=now - timedelta(days=2), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Annika Johansson", email="a.johansson@volvo.com",
                    phone="+46 31 66 00 00", company="Volvo Group",
                    country="Sweden", job_title="Manufacturing AI Specialist",
                    job_details="We are piloting AI quality control for our Gothenburg engine assembly line. Interested in visual inspection AI and integration with our existing MES (SAP ME).",
                    submitted_at=now - timedelta(days=2, hours=9), status="ACTIVE",
                ),
                ContactSubmission(
                    name="David Okafor", email="d.okafor@dangotecement.com",
                    phone="+234 1 460 4640", company="Dangote Cement",
                    country="Nigeria", job_title="Plant Operations Manager",
                    job_details="Our Obajana plant runs 3 kiln lines. We need predictive maintenance AI to reduce kiln refractory failures and cut our maintenance cost-per-tonne by at least 20%.",
                    submitted_at=now - timedelta(days=3), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Rachel Thompson", email="r.thompson@edf-energy.com",
                    phone="+44 20 7242 9050", company="EDF Energy",
                    country="United Kingdom", job_title="Nuclear Operations Analyst",
                    job_details="Requesting a detailed demo on safety-critical AI monitoring for nuclear generation assets. Must meet ONR regulatory requirements and support air-gapped deployment.",
                    submitted_at=now - timedelta(days=4), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Liang Wei", email="l.wei@byd-auto.com",
                    phone="+86 755 8988 8888", company="BYD Auto",
                    country="China", job_title="Robotics & AI Integration Lead",
                    job_details="Looking for an AI partner to optimise battery cell production in our Chongqing gigafactory. Focus on yield improvement and electrolyte dispensing accuracy.",
                    submitted_at=now - timedelta(days=5), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Fatima Al-Zahrani", email="f.alzahrani@sabic.com",
                    phone="+966 1 225 8000", company="SABIC",
                    country="Saudi Arabia", job_title="Process Excellence Manager",
                    job_details="Interested in AI-driven process optimisation for our petrochemical cracker units. Require integration with existing Honeywell DCS and historian systems.",
                    submitted_at=now - timedelta(days=6), status="INACTIVE",
                ),
                ContactSubmission(
                    name="Tom Riordan", email="t.riordan@enbridgeinc.com",
                    phone="+1 403 231 3900", company="Enbridge Inc.",
                    country="Canada", job_title="Pipeline Integrity Engineer",
                    job_details="Evaluating AI corrosion and anomaly detection for our 40,000km pipeline network. Must integrate with ILI tool data and SCADA systems.",
                    submitted_at=now - timedelta(days=7), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Ingrid Hoffmann", email="i.hoffmann@thyssenkrupp.com",
                    phone="+49 201 844 0", company="thyssenkrupp AG",
                    country="Germany", job_title="Industry 4.0 Programme Director",
                    job_details="Strategic-level enquiry regarding an enterprise licence covering 12 steel plants across Germany and Brazil. Need SLA guarantees, multi-tenant cloud, and on-premise options.",
                    submitted_at=now - timedelta(days=9), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Marcus Webb", email="m.webb@drax.com",
                    phone="+44 1757 618381", company="Drax Power",
                    country="United Kingdom", job_title="Asset Performance Manager",
                    job_details="Looking for biomass boiler health monitoring and automated fuel-feed optimisation at our North Yorkshire plant. Current baseline: 87% availability  target 95%+.",
                    submitted_at=now - timedelta(days=11), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Yuki Tanaka", email="y.tanaka@jfe-steel.com",
                    phone="+81 3 3587 4111", company="JFE Steel Corporation",
                    country="Japan", job_title="Smart Factory Programme Lead",
                    job_details="Interested in AI-based surface defect detection for cold-rolling mills at our Chiba works. We produce 9 million tonnes per year and a 0.5% quality yield gain is our business case.",
                    submitted_at=now - timedelta(days=13), status="INACTIVE",
                ),
                ContactSubmission(
                    name="Elena Vasquez", email="e.vasquez@acciona.es",
                    phone="+34 91 663 2850", company="Acciona Energía",
                    country="Spain", job_title="Renewable Asset Manager",
                    job_details="Seeking AI-driven wind turbine performance optimisation and blade health monitoring for our 220-turbine portfolio across Spain and Portugal.",
                    submitted_at=now - timedelta(days=15), status="ACTIVE",
                ),
                ContactSubmission(
                    name="Benjamin Kruger", email="b.kruger@eskom.co.za",
                    phone="+27 11 800 8111", company="Eskom Holdings",
                    country="South Africa", job_title="Power Station Technology Lead",
                    job_details="Evaluating ALINSIGHT for coal power plant boiler condition monitoring and maintenance scheduling. Interested in ROI modelling based on our existing outage history data.",
                    submitted_at=now - timedelta(days=18), status="INACTIVE",
                ),
            ]
            db.add_all(seeds)
            db.commit()

        if db.query(Testimonial).count() == 0:
            now = datetime.utcnow()
            testimonials = [
                Testimonial(
                    name="Alicia Morgan",
                    company="NorthSea Manufacturing",
                    role="Operations Director",
                    rating=5,
                    title="A practical platform that delivered fast",
                    review="ALINSIGHT gave our production team a single operational view within weeks. The recommendations were specific, measurable, and easy to roll out across shifts.",
                    submitted_at=now - timedelta(hours=2),
                ),
                Testimonial(
                    name="Dr. Omar Haddad",
                    company="Gulf Energy Systems",
                    role="Asset Reliability Lead",
                    rating=5,
                    title="Predictive maintenance that actually reduced downtime",
                    review="We were looking for a system that could explain its alerts, not just raise them. The platform helped us reduce false positives while improving asset uptime.",
                    submitted_at=now - timedelta(hours=7),
                ),
                Testimonial(
                    name="Sophie Laurent",
                    company="Metro Process Group",
                    role="Digital Transformation Manager",
                    rating=4,
                    title="Clear value for an industrial team",
                    review="The onboarding was structured and the interface is straightforward for non-technical operators. It became easier for us to track exceptions and escalation paths.",
                    submitted_at=now - timedelta(days=1),
                ),
                Testimonial(
                    name="Kenji Watanabe",
                    company="Shinra Robotics",
                    role="Factory Automation Lead",
                    rating=5,
                    title="Strong integration story",
                    review="We integrated the system into our existing dashboards without major rework. That mattered more than flashy features and made adoption smoother.",
                    submitted_at=now - timedelta(days=2),
                ),
                Testimonial(
                    name="Priya Sethi",
                    company="Apex Steel Works",
                    role="VP, Manufacturing Excellence",
                    rating=5,
                    title="Useful for operational leadership",
                    review="The review cycle helped our plant managers compare issues across lines, which made prioritisation much faster. It feels built for real operations rather than demos.",
                    submitted_at=now - timedelta(days=3),
                ),
                Testimonial(
                    name="Michael Torres",
                    company="Summit Utilities",
                    role="Grid Innovation Lead",
                    rating=4,
                    title="A good balance of insight and usability",
                    review="We wanted actionable recommendations without adding complexity for our teams. This product sits in that middle ground well.",
                    submitted_at=now - timedelta(days=4),
                ),
                Testimonial(
                    name="Nadia El-Amin",
                    company="BlueRiver Chemicals",
                    role="Process Engineer",
                    rating=5,
                    title="Helpful from day one",
                    review="The platform highlighted bottlenecks we had normalized for years. That kind of perspective is what made the rollout worthwhile.",
                    submitted_at=now - timedelta(days=5),
                ),
                Testimonial(
                    name="Haruto Sato",
                    company="Osaka Advanced Works",
                    role="Head of Quality Systems",
                    rating=5,
                    title="Exactly the level of detail we needed",
                    review="We use it as part of our daily review process now. It gives our supervisors enough context to act without adding noise.",
                    submitted_at=now - timedelta(days=6),
                ),
                Testimonial(
                    name="Elena Petrova",
                    company="Baltic Renewables",
                    role="Operations Analyst",
                    rating=5,
                    title="Excellent for cross-team visibility",
                    review="It brought maintenance and operations into the same conversation. That alone improved our response times for recurring issues.",
                    submitted_at=now - timedelta(days=8),
                ),
                Testimonial(
                    name="Rahul Mehta",
                    company="Harbor Logistics",
                    role="Program Manager",
                    rating=4,
                    title="Practical and easy to adopt",
                    review="We did not need a long learning curve. The interface and summary cards made it simple for the team to review important updates quickly.",
                    submitted_at=now - timedelta(days=9),
                ),
                Testimonial(
                    name="Grace Bennett",
                    company="NorthGrid Energy",
                    role="Senior Reliability Engineer",
                    rating=5,
                    title="Good fit for enterprise operations",
                    review="We have already recommended it internally for other sites because the signal-to-noise ratio is strong and the workflow is easy to follow.",
                    submitted_at=now - timedelta(days=10),
                ),
                Testimonial(
                    name="Lucas Meyer",
                    company="Continental Controls",
                    role="Plant Manager",
                    rating=5,
                    title="A product our operators trust",
                    review="The review section gave us a useful way to collect feedback from frontline users. That feedback loop has been one of the most valuable parts.",
                    submitted_at=now - timedelta(days=12),
                ),
            ]
            db.add_all(testimonials)
            db.commit()

        if db.query(EventRegistration).count() == 0:
            now = datetime.utcnow()
            event_seeds = [
                EventRegistration(
                    name="Sarah Johnson", email="sarah.j@techcorp.com",
                    phone="+1 555-0101", company="TechCorp",
                    ticket_type="VIP", notes="Interested in AI networking.",
                    submitted_at=now - timedelta(hours=5),
                ),
                EventRegistration(
                    name="Michael Chen", email="m.chen@innovate.io",
                    phone="+1 555-0102", company="Innovate IO",
                    ticket_type="General", notes="First time attending.",
                    submitted_at=now - timedelta(days=1),
                ),
                EventRegistration(
                    name="Emma Wilson", email="emma.w@globalsolutions.com",
                    phone="+44 20 7946 0000", company="Global Solutions",
                    ticket_type="Student", notes="Looking for internship opportunities.",
                    submitted_at=now - timedelta(days=2),
                ),
                EventRegistration(
                    name="David Smith", email="d.smith@manufacturing.net",
                    phone="+1 555-0103", company="Modern Manufacturing",
                    ticket_type="General", notes="",
                    submitted_at=now - timedelta(days=3),
                ),
                EventRegistration(
                    name="Lisa Wong", email="lisa.wong@futuretech.sg",
                    phone="+65 6789 0000", company="FutureTech Singapore",
                    ticket_type="VIP", notes="Speaking in session 3.",
                    submitted_at=now - timedelta(days=4),
                ),
            ]
            db.add_all(event_seeds)
            db.commit()

        if db.query(Admin).count() == 0:
            default_admin = Admin(
                username=config.ADMIN_USERNAME,
                password_hash=pwd_context.hash(config.ADMIN_PASSWORD)
            )
            db.add(default_admin)
            db.commit()
    finally:
        db.close()


class Database:
    def add_submission(self, name, email, phone, company, country, job_title, job_details):
        db = SessionLocal()
        try:
            entry = ContactSubmission(
                name=name, email=email, phone=phone,
                company=company, country=country,
                job_title=job_title, job_details=job_details,
            )
            db.add(entry)
            db.commit()
            db.refresh(entry)
            return entry
        finally:
            db.close()

    def get_submissions(self):
        db = SessionLocal()
        try:
            return db.query(ContactSubmission).order_by(
                ContactSubmission.submitted_at.desc()
            ).all()
        finally:
            db.close()

    def get_stats(self):
        db = SessionLocal()
        try:
            total = db.query(ContactSubmission).count()
            active = db.query(ContactSubmission).filter(
                ContactSubmission.status == "ACTIVE"
            ).count()
            return {"total": total, "active": active}
        finally:
            db.close()

    def delete_submission(self, lead_id: int) -> bool:
        db = SessionLocal()
        try:
            sub = db.query(ContactSubmission).filter(ContactSubmission.id == lead_id).first()
            if sub:
                db.delete(sub)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def toggle_status(self, lead_id: int) -> str:
        db = SessionLocal()
        try:
            sub = db.query(ContactSubmission).filter(ContactSubmission.id == lead_id).first()
            if sub:
                sub.status = "INACTIVE" if sub.status == "ACTIVE" else "ACTIVE"
                db.commit()
                return sub.status
            return "NOT_FOUND"
        finally:
            db.close()

    def add_reply(self, lead_id: int, reply_text: str):
        db = SessionLocal()
        try:
            sub = db.query(ContactSubmission).filter(ContactSubmission.id == lead_id).first()
            if sub:
                sub.reply_text = reply_text
                sub.replied_at = datetime.utcnow()
                db.commit()
                return True
            return False
        finally:
            db.close()

    def get_monthly_counts(self) -> list:
        db = SessionLocal()
        try:
            now = datetime.utcnow()
            result = []
            for i in range(5, -1, -1):
                year = now.year
                month = now.month - i
                while month <= 0:
                    month += 12
                    year -= 1
                month_start = datetime(year, month, 1)
                if month == 12:
                    month_end = datetime(year + 1, 1, 1)
                else:
                    month_end = datetime(year, month + 1, 1)
                count = db.query(ContactSubmission).filter(
                    ContactSubmission.submitted_at >= month_start,
                    ContactSubmission.submitted_at < month_end,
                ).count()
                result.append({"month": month_start.strftime("%b '%y"), "count": count})
            return result
        finally:
            db.close()

    def add_testimonial(self, name, company, role, rating, title, review):
        db = SessionLocal()
        try:
            entry = Testimonial(
                name=name,
                company=company,
                role=role,
                rating=rating,
                title=title,
                review=review,
            )
            db.add(entry)
            db.commit()
            db.refresh(entry)
            return entry
        finally:
            db.close()

    def add_registration(self, name, email, phone, company, ticket_type, notes):
        db = SessionLocal()
        try:
            entry = EventRegistration(
                name=name,
                email=email,
                phone=phone,
                company=company,
                ticket_type=ticket_type,
                notes=notes,
            )
            db.add(entry)
            db.commit()
            db.refresh(entry)
            return entry
        finally:
            db.close()

    def get_registrations(self):
        db = SessionLocal()
        try:
            return db.query(EventRegistration).order_by(EventRegistration.submitted_at.desc()).all()
        finally:
            db.close()

    def get_testimonials(self, page: int = 1, per_page: int = 6):
        db = SessionLocal()
        try:
            offset = max(page - 1, 0) * per_page
            return db.query(Testimonial).order_by(Testimonial.submitted_at.desc()).offset(offset).limit(per_page).all()
        finally:
            db.close()

    def count_testimonials(self) -> int:
        db = SessionLocal()
        try:
            return db.query(Testimonial).count()
        finally:
            db.close()

    def get_home_testimonials(self):
        import random
        db = SessionLocal()
        try:
            # Get the most recent one
            recent = db.query(Testimonial).order_by(Testimonial.submitted_at.desc()).first()
            if not recent:
                return []
            
            # Get all others
            others = db.query(Testimonial).filter(Testimonial.id != recent.id).all()
            
            # Pick 2 random from others if possible
            random_ones = random.sample(others, min(len(others), 2))
            
            return [recent] + random_ones
        finally:
            db.close()

    def get_admin_by_username(self, username: str):
        db = SessionLocal()
        try:
            return db.query(Admin).filter(Admin.username == username).first()
        finally:
            db.close()

    def verify_password(self, plain_password: str, hashed_password: str):
        return pwd_context.verify(plain_password, hashed_password)

    def get_admins(self):
        db = SessionLocal()
        try:
            return db.query(Admin).all()
        finally:
            db.close()

    def add_admin(self, username, password):
        db = SessionLocal()
        try:
            hashed = pwd_context.hash(password)
            entry = Admin(username=username, password_hash=hashed)
            db.add(entry)
            db.commit()
            db.refresh(entry)
            return entry
        finally:
            db.close()

    def update_admin_password(self, admin_id, new_password):
        db = SessionLocal()
        try:
            admin = db.query(Admin).filter(Admin.id == admin_id).first()
            if admin:
                admin.password_hash = pwd_context.hash(new_password)
                db.commit()
                return True
            return False
        finally:
            db.close()

    def delete_admin(self, admin_id):
        db = SessionLocal()
        try:
            admin = db.query(Admin).filter(Admin.id == admin_id).first()
            if admin:
                db.delete(admin)
                db.commit()
                return True
            return False
        finally:
            db.close()

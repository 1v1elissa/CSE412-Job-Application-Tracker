from flask import render_template, request, redirect, url_for, session
from app.database.database import get_db_connection
from app.routes.companies import register_company_routes
from app.routes.positions import register_position_routes
from app.routes.applications import register_application_routes
from app.routes.skills import register_skill_routes
from app.routes.interviews import register_interview_routes
from werkzeug.security import generate_password_hash, check_password_hash
from psycopg.errors import UniqueViolation

def register_routes(app):
    register_company_routes(app) #companies page (Gabriela Martinez)
    register_position_routes(app) #positions page (Gabriela Martinez)

    register_application_routes(app)
    register_skill_routes(app) #skills page
    register_interview_routes(app) #interviews page

    @app.route("/")
    def landing_page():
        return render_template("landing_page.html")


    @app.route("/login", methods=["GET", "POST"])
    def login():

        if request.method == "POST":

            email = request.form.get("email")
            password = request.form.get("password")

            connection = get_db_connection()

            try:
                cursor = connection.cursor()

                cursor.execute("""
                    SELECT user_id, name, email, password
                    FROM users
                    WHERE email = %s
                """, (email,))

                user = cursor.fetchone()
                cursor.close()

            finally:
                connection.close()

            # Check whether the user exists and the password is correct
            if user and check_password_hash(user[3], password):

                session["user_id"] = user[0]
                session["user_name"] = user[1]

                return redirect(url_for("dashboard"))

            return render_template(
                "login.html",
                error="Invalid email or password."
            )

        return render_template("login.html")

    @app.route("/signup", methods=["GET", "POST"])
    def signup():

        if request.method == "POST":

            name = request.form.get("name")
            email = request.form.get("email")
            password = request.form.get("password")
            confirm_password = request.form.get("confirm_password")

            # Check whether passwords match
            if password != confirm_password:
                return render_template(
                    "signup.html",
                    error="Passwords do not match."
                )

            grad_year = request.form.get("grad_year")
            university = request.form.get("university")

            # Validate graduation year if provided
            if grad_year:
                try:
                    grad_year = int(grad_year)
                except ValueError:
                    return render_template(
                        "signup.html",
                        error="Please enter a valid graduation year."
                    )
            else:
                grad_year = None

            # Hash the password before storing it
            hashed_password = generate_password_hash(password)

            connection = get_db_connection()

            try:
                cursor = connection.cursor()

                cursor.execute("""
                    INSERT INTO users (
                        name,
                        email,
                        password,
                        grad_year,
                        university
                    )
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    name,
                    email,
                    hashed_password,
                    grad_year,
                    university
                ))

                connection.commit()
                cursor.close()

            except UniqueViolation:
                connection.rollback()

                return render_template(
                    "signup.html",
                    error="An account with this email already exists."
                )

            finally:
                connection.close()

            return redirect(url_for("login"))

        return render_template("signup.html")


    @app.route("/dashboard")
    def dashboard():

        # Redirect users who are not logged in
        if "user_id" not in session:
            return redirect(url_for("login"))

        # Get the ID of the currently logged-in user
        user_id = session["user_id"]

        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            # Count applications
            cursor.execute("""
                SELECT COUNT(*)
                FROM application
                WHERE user_id = %s
            """, (user_id,))

            total_applications = cursor.fetchone()[0]

            # Count interviews
            cursor.execute("""
                SELECT COUNT(*)
                FROM interview i
                JOIN application a
                    ON i.application_id = a.application_id
                WHERE a.user_id = %s
            """, (user_id,))

            total_interviews = cursor.fetchone()[0]

            # Get the five most recent applications and their latest status
            cursor.execute("""
                SELECT
                    a.application_id,
                    c.company_name,
                    p.job_title,
                    a.date_applied,
                    (
                        SELECT su.status_label
                        FROM status_update su
                        WHERE su.application_id = a.application_id
                        ORDER BY su.updated_at DESC
                        LIMIT 1
                    ) AS current_status
                FROM application a
                JOIN position p
                    ON a.position_id = p.position_id
                JOIN company c
                    ON p.company_id = c.company_id
                WHERE a.user_id = %s
                ORDER BY a.date_applied DESC
                LIMIT 5
            """, (user_id,))

            recent_applications = cursor.fetchall()
            
            # For the "Search Open Positions" dropdowns (Gabriela)
            cursor.execute("SELECT company_id, company_name FROM company ORDER BY company_name")
            search_companies = cursor.fetchall()

            cursor.execute("""
                SELECT DISTINCT job_type
                FROM position
                WHERE job_type IS NOT NULL
                ORDER BY job_type
            """)
            search_job_types = [row[0] for row in cursor.fetchall()]
            
            cursor.execute("""
                SELECT
                    p.position_id,
                    c.company_name,
                    p.job_title,
                    STRING_AGG(DISTINCT s.skill_name, ', ' ORDER BY s.skill_name) AS matching_skills,
                    COUNT(DISTINCT s.skill_id) AS matching_skill_count
                FROM position p
                JOIN company c ON p.company_id = c.company_id
                JOIN position_skill ps ON p.position_id = ps.position_id
                JOIN skill s ON ps.skill_id = s.skill_id
                JOIN user_skill us ON s.skill_id = us.skill_id
                WHERE us.user_id = %s
                GROUP BY p.position_id, c.company_name, p.job_title
                ORDER BY matching_skill_count DESC, p.job_title
                LIMIT 5
            """, (user_id,))

            skill_matched_positions = cursor.fetchall()
            
            cursor.close()

        finally:
            connection.close()

        return render_template(
            "dashboard.html",
            total_applications=total_applications,
            total_interviews=total_interviews,
            recent_applications=recent_applications,
            search_companies=search_companies,
            search_job_types=search_job_types,
            skill_matched_positions=skill_matched_positions
        )

    @app.route("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

from flask import render_template
from app.database.database import get_db_connection
from app.routes.companies import register_company_routes
from app.routes.positions import register_position_routes
from app.routes.applications import register_application_routes


def register_routes(app):
    register_company_routes(app) #companies page (Gabriela Martinez)
    register_position_routes(app) #positions page (Gabriela Martinez)

    register_application_routes(app)

    @app.route("/")
    def landing_page():
        return render_template("landing_page.html")

    @app.route("/login")
    def login():
        return render_template("login.html")

    @app.route("/signup")
    def signup():
        return render_template("signup.html")

    @app.route("/dashboard")
    def dashboard():

        # Temporary: Melissa's sample user ID from Phase 2
        user_id = 2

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
            cursor.close()

        finally:
            connection.close()

        return render_template(
            "dashboard.html",
            total_applications=total_applications,
            total_interviews=total_interviews,
            recent_applications=recent_applications,
            search_companies=search_companies,
            search_job_types=search_job_types
        )

    @app.route("/db-test")
    def db_test():
        try:
            connection = get_db_connection()
            connection.close()

            return "Database connection successful!"

        except Exception as e:
            return f"Database connection failed: {e}", 500

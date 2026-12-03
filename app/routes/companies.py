# Companies page (Gabriela Martinez)
# Lists every company with how many positions it has, and lets the user add a new company.

import psycopg
from flask import render_template, request, redirect, url_for
from app.database.database import get_db_connection


def register_company_routes(app):

    @app.route("/companies", methods=["GET", "POST"])
    def companies():
        error = None
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            # INSERT: add a new company from the form
            if request.method == "POST":
                company_name = request.form.get("company_name", "").strip()
                industry = request.form.get("industry", "").strip() or None
                location = request.form.get("location", "").strip() or None
                website = request.form.get("website", "").strip() or None

                if not company_name:
                    error = "Company name is required."
                else:
                    try:
                        cursor.execute("""
                            INSERT INTO company (company_name, industry, location, website)
                            VALUES (%s, %s, %s, %s)
                        """, (company_name, industry, location, website))
                        connection.commit()

                        # redirect so refreshing the page doesn't add the company twice
                        return redirect(url_for("companies"))

                    except psycopg.errors.UniqueViolation:
                        # company_name is UNIQUE in the schema
                        connection.rollback()
                        error = f'A company named "{company_name}" already exists.'

            # QUERY: every company and how many positions it has
            cursor.execute("""
                SELECT
                    c.company_id,
                    c.company_name,
                    c.industry,
                    c.location,
                    c.website,
                    COUNT(p.position_id) AS position_count
                FROM company c
                LEFT JOIN position p
                    ON p.company_id = c.company_id
                GROUP BY c.company_id
                ORDER BY c.company_name
            """)
            company_list = cursor.fetchall()
            cursor.close()

        finally:
            connection.close()

        return render_template(
            "companies.html",
            companies=company_list,
            error=error,
            form=request.form
        )
import psycopg
from flask import render_template, request, redirect, url_for, session
from app.database.database import get_db_connection


def register_interview_routes(app):

    @app.route("/interviews", methods=["GET", "POST"])
    def interviews():
        if "user_id" not in session:
            return redirect(url_for("login"))

        user_id = session["user_id"]
        error = None
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            if request.method == "POST":
                application_id = request.form.get("application_id", "").strip()
                round_number = request.form.get("round_number", "").strip()
                interview_date = request.form.get("interview_date", "").strip() or None
                interview_type = request.form.get("interview_type", "").strip() or None
                notes = request.form.get("notes", "").strip() or None
                contact_id = request.form.get("contact_id", "").strip() or None

                if not application_id or not round_number:
                    error = "Application and round number are required."
                else:
                    try:
                        cursor.execute("""
                            INSERT INTO interview
                                (application_id, round_number, interview_date, interview_type, notes)
                            VALUES (%s, %s, %s, %s, %s)
                        """, (application_id, round_number, interview_date, interview_type, notes))

                        # Optional: link an interviewer from contact table
                        if contact_id:
                            cursor.execute("""
                                INSERT INTO interview_contact (application_id, round_number, contact_id)
                                VALUES (%s, %s, %s)
                            """, (application_id, round_number, contact_id))

                        connection.commit()
                        return redirect(url_for("interviews", message="Interview scheduled."))
                    except psycopg.errors.UniqueViolation:
                        connection.rollback()
                        error = "That round number already exists for the selected application."

            # Query 1: Fetch all interviews for the logged-in user (including linked interviewers)
            cursor.execute("""
                SELECT
                    i.application_id,
                    i.round_number,
                    c.company_name,
                    p.job_title,
                    i.interview_date,
                    i.interview_type,
                    i.notes,
                    STRING_AGG(ct.full_name, ', ') AS interviewers
                FROM interview i
                JOIN application a ON i.application_id = a.application_id
                JOIN position p ON a.position_id = p.position_id
                JOIN company c ON p.company_id = c.company_id
                LEFT JOIN interview_contact ic
                    ON i.application_id = ic.application_id AND i.round_number = ic.round_number
                LEFT JOIN contact ct ON ic.contact_id = ct.contact_id
                WHERE a.user_id = %s
                GROUP BY i.application_id, i.round_number, c.company_name, p.job_title,
                         i.interview_date, i.interview_type, i.notes
                ORDER BY i.interview_date ASC NULLS LAST
            """, (user_id,))
            interview_list = cursor.fetchall()

            # Query 2: Fetch user's applications for the "Schedule Interview" dropdown
            cursor.execute("""
                SELECT a.application_id, c.company_name, p.job_title
                FROM application a
                JOIN position p ON a.position_id = p.position_id
                JOIN company c ON p.company_id = c.company_id
                WHERE a.user_id = %s
                ORDER BY c.company_name, p.job_title
            """, (user_id,))
            user_applications = cursor.fetchall()

            # Query 3: Fetch user's contacts for optional interviewer linking
            cursor.execute("""
                SELECT ct.contact_id, ct.full_name, c.company_name
                FROM contact ct
                JOIN company c ON ct.company_id = c.company_id
                WHERE ct.user_id = %s
                ORDER BY ct.full_name
            """, (user_id,))
            user_contacts = cursor.fetchall()

            cursor.close()
        finally:
            connection.close()

        return render_template(
            "interviews.html",
            interviews=interview_list,
            applications=user_applications,
            contacts=user_contacts,
            error=error,
            message=request.args.get("message")
        )

    @app.route("/interviews/<int:application_id>/<int:round_number>/edit", methods=["GET", "POST"])
    def edit_interview(application_id, round_number):
        if "user_id" not in session:
            return redirect(url_for("login"))

        error = None
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            if request.method == "POST":
                interview_date = request.form.get("interview_date", "").strip() or None
                interview_type = request.form.get("interview_type", "").strip() or None
                notes = request.form.get("notes", "").strip() or None

                cursor.execute("""
                    UPDATE interview
                    SET interview_date = %s,
                        interview_type = %s,
                        notes = %s
                    WHERE application_id = %s AND round_number = %s
                """, (interview_date, interview_type, notes, application_id, round_number))
                connection.commit()
                return redirect(url_for("interviews", message="Interview rescheduled."))

            cursor.execute("""
                SELECT i.application_id, i.round_number, c.company_name, p.job_title,
                       i.interview_date, i.interview_type, i.notes
                FROM interview i
                JOIN application a ON i.application_id = a.application_id
                JOIN position p ON a.position_id = p.position_id
                JOIN company c ON p.company_id = c.company_id
                WHERE i.application_id = %s AND i.round_number = %s
            """, (application_id, round_number))
            interview = cursor.fetchone()
            cursor.close()
        finally:
            connection.close()

        if interview is None:
            return redirect(url_for("interviews", message="Interview not found."))

        return render_template("edit_interview.html", interview=interview, error=error)

    @app.route("/interviews/<int:application_id>/<int:round_number>/delete", methods=["POST"])
    def delete_interview(application_id, round_number):
        if "user_id" not in session:
            return redirect(url_for("login"))

        connection = get_db_connection()

        try:
            cursor = connection.cursor()
            # interview_contact has ON DELETE CASCADE from interview in schema.sql
            cursor.execute("""
                DELETE FROM interview
                WHERE application_id = %s AND round_number = %s
            """, (application_id, round_number))
            connection.commit()
            cursor.close()
        finally:
            connection.close()

        return redirect(url_for("interviews", message="Interview deleted."))
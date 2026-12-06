import psycopg
from flask import render_template, request, redirect, url_for, session
from app.database.database import get_db_connection


def register_skill_routes(app):

    @app.route("/skills", methods=["GET", "POST"])
    def skills():
        if "user_id" not in session:
            return redirect(url_for("login"))

        user_id = session["user_id"]
        error = None
        connection = get_db_connection()

        try:
            cursor = connection.cursor()

            if request.method == "POST":
                skill_id = request.form.get("skill_id", "").strip()
                new_skill_name = request.form.get("new_skill_name", "").strip()
                proficiency = request.form.get("proficiency", "").strip() or "Intermediate"

                if not skill_id and not new_skill_name:
                    error = "Please select an existing skill or enter a new skill name."
                else:
                    # If user typed a brand-new skill, insert into skill table first
                    if new_skill_name:
                        cursor.execute("""
                            INSERT INTO skill (skill_name)
                            VALUES (%s)
                            ON CONFLICT (skill_name) DO UPDATE SET skill_name = EXCLUDED.skill_name
                            RETURNING skill_id
                        """, (new_skill_name,))
                        skill_id = cursor.fetchone()[0]

                    # Link skill to user (or update proficiency if already added)
                    cursor.execute("""
                        INSERT INTO user_skill (user_id, skill_id, proficiency)
                        VALUES (%s, %s, %s)
                        ON CONFLICT (user_id, skill_id)
                        DO UPDATE SET proficiency = EXCLUDED.proficiency
                    """, (user_id, skill_id, proficiency))
                    connection.commit()
                    return redirect(url_for("skills", message="Skill saved."))

            # Query 1: Fetch logged-in user's skills
            cursor.execute("""
                SELECT s.skill_id, s.skill_name, us.proficiency
                FROM user_skill us
                JOIN skill s ON us.skill_id = s.skill_id
                WHERE us.user_id = %s
                ORDER BY s.skill_name ASC
            """, (user_id,))
            user_skills = cursor.fetchall()

            # Query 2: Fetch all available skills for dropdown
            cursor.execute("SELECT skill_id, skill_name FROM skill ORDER BY skill_name ASC")
            all_skills = cursor.fetchall()

            # Query 3: Skill gap query (skills required by positions that user doesn't have yet)
            cursor.execute("""
                SELECT c.company_name, p.job_title, s.skill_name, ps.importance
                FROM position_skill ps
                JOIN position p ON ps.position_id = p.position_id
                JOIN company c ON p.company_id = c.company_id
                JOIN skill s ON ps.skill_id = s.skill_id
                WHERE ps.skill_id NOT IN (
                    SELECT skill_id FROM user_skill WHERE user_id = %s
                )
                ORDER BY c.company_name, p.job_title, s.skill_name
            """, (user_id,))
            missing_skills = cursor.fetchall()

            cursor.close()
        finally:
            connection.close()

        return render_template(
            "skills.html",
            user_skills=user_skills,
            all_skills=all_skills,
            missing_skills=missing_skills,
            error=error,
            message=request.args.get("message")
        )

    @app.route("/skills/<int:skill_id>/update", methods=["POST"])
    def update_skill(skill_id):
        if "user_id" not in session:
            return redirect(url_for("login"))

        user_id = session["user_id"]
        proficiency = request.form.get("proficiency", "Intermediate")
        connection = get_db_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                UPDATE user_skill
                SET proficiency = %s
                WHERE user_id = %s AND skill_id = %s
            """, (proficiency, user_id, skill_id))
            connection.commit()
            cursor.close()
        finally:
            connection.close()

        return redirect(url_for("skills", message="Proficiency updated."))

    @app.route("/skills/<int:skill_id>/delete", methods=["POST"])
    def delete_skill(skill_id):
        if "user_id" not in session:
            return redirect(url_for("login"))

        user_id = session["user_id"]
        connection = get_db_connection()

        try:
            cursor = connection.cursor()
            cursor.execute("""
                DELETE FROM user_skill
                WHERE user_id = %s AND skill_id = %s
            """, (user_id, skill_id))
            connection.commit()
            cursor.close()
        finally:
            connection.close()

        return redirect(url_for("skills", message="Skill removed."))
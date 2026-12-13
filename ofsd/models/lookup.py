from db import get_db


class _SharedNameModel:
    """Shared, uniquely named entries (BR-06). Subclasses set the table metadata."""

    table = id_col = junction = None

    @classmethod
    def all(cls):
        return get_db().execute(
            f"SELECT * FROM {cls.table} ORDER BY name"
        ).fetchall()

    @classmethod
    def get_or_create(cls, name):
        name = " ".join((name or "").split())[:100]
        if not name:
            return None
        db = get_db()
        row = db.execute(
            f"SELECT {cls.id_col} FROM {cls.table} WHERE name = ?", (name,)
        ).fetchone()
        if row:
            return row[cls.id_col]
        return db.execute(f"INSERT INTO {cls.table} (name) VALUES (?)", (name,)).lastrowid

    @classmethod
    def parse(cls, text):
        """Comma/newline separated names -> unique list."""
        seen, out = set(), []
        for part in (text or "").replace("\n", ",").split(","):
            part = " ".join(part.split())
            if part and part.lower() not in seen:
                seen.add(part.lower())
                out.append(part)
        return out


class ExpertiseModel(_SharedNameModel):
    table, id_col, junction = "expertise_area", "expertise_id", "faculty_expertise"


class InterestModel(_SharedNameModel):
    table, id_col, junction = "professional_interest", "interest_id", "faculty_interest"

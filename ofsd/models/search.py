"""SearchCriteria (value object) and FacultySearchBuilder (Builder pattern)."""
from dataclasses import dataclass


@dataclass
class SearchCriteria:
    name: str = ""
    university_id: int | None = None
    department_id: int | None = None
    course: str = ""
    expertise: str = ""
    interest: str = ""

    @classmethod
    def from_args(cls, args):
        def num(key):
            v = (args.get(key) or "").strip()
            return int(v) if v.isdigit() else None

        return cls(
            name=(args.get("name") or "").strip(),
            university_id=num("university_id"),
            department_id=num("department_id"),
            course=(args.get("course") or "").strip(),
            expertise=(args.get("expertise") or "").strip(),
            interest=(args.get("interest") or "").strip(),
        )

    def is_empty(self):
        return not any([self.name, self.university_id, self.department_id,
                        self.course, self.expertise, self.interest])


def _like(text):
    esc = text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{esc}%"


class FacultySearchBuilder:
    """Builds a parameterised SQL query step by step (all criteria AND-ed, FR-18).

    Only bound parameters are used, never string concatenation of user input (NFR-05).
    """

    BASE = """FROM faculty f
              JOIN department d ON d.department_id = f.department_id
              JOIN university u ON u.university_id = d.university_id"""

    def __init__(self):
        self._where, self._params = [], []

    def with_name(self, name):
        if name:
            self._where.append("f.full_name LIKE ? ESCAPE '\\'")
            self._params.append(_like(name))
        return self

    def with_university(self, university_id):
        if university_id:
            self._where.append("u.university_id = ?")
            self._params.append(university_id)
        return self

    def with_department(self, department_id):
        if department_id:
            self._where.append("d.department_id = ?")
            self._params.append(department_id)
        return self

    def with_course(self, text):
        if text:
            self._where.append(
                """EXISTS (SELECT 1 FROM faculty_course fc JOIN course c USING (course_id)
                          WHERE fc.faculty_id = f.faculty_id
                          AND (c.course_name LIKE ? ESCAPE '\\' OR c.course_code LIKE ? ESCAPE '\\'))"""
            )
            self._params += [_like(text)] * 2
        return self

    def with_expertise(self, text):
        if text:
            self._where.append(
                """EXISTS (SELECT 1 FROM faculty_expertise fe JOIN expertise_area e USING (expertise_id)
                          WHERE fe.faculty_id = f.faculty_id AND e.name LIKE ? ESCAPE '\\')"""
            )
            self._params.append(_like(text))
        return self

    def with_interest(self, text):
        if text:
            self._where.append(
                """EXISTS (SELECT 1 FROM faculty_interest fi JOIN professional_interest p USING (interest_id)
                          WHERE fi.faculty_id = f.faculty_id AND p.name LIKE ? ESCAPE '\\')"""
            )
            self._params.append(_like(text))
        return self

    def from_criteria(self, c: SearchCriteria):
        return (self.with_name(c.name).with_university(c.university_id)
                .with_department(c.department_id).with_course(c.course)
                .with_expertise(c.expertise).with_interest(c.interest))

    def build(self, select, tail=""):
        where = (" WHERE " + " AND ".join(self._where)) if self._where else ""
        return f"SELECT {select} {self.BASE}{where} {tail}", list(self._params)

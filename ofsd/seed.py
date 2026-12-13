"""Demo data. All names are fictional. Default admin: admin / admin123 (change it!)."""
from db import get_db
from models import (AdminModel, CourseModel, DepartmentModel, ExpertiseModel,
                    FacultyModel, InterestModel, UniversityModel)


class _Form(dict):
    """Minimal stand-in for request.form (needs getlist)."""
    def getlist(self, key):
        v = self.get(key, [])
        return v if isinstance(v, list) else [v]


UNIVERSITIES = [
    ("Delta Technical University", "Mansoura", "Egypt"),
    ("Nile Science University", "Cairo", "Egypt"),
    ("Red Sea College of Engineering", "Hurghada", "Egypt"),
]
DEPARTMENTS = {
    "Delta Technical University": ["Computer Science", "Electrical Engineering"],
    "Nile Science University": ["Computer Science", "Mathematics", "Physics"],
    "Red Sea College of Engineering": ["Civil Engineering", "Information Systems"],
}
FACULTY = [
    # name, title, email, uni, dept, courses, expertise, interests
    ("Dr. Laila Hassan", "Professor", "laila.hassan@delta.example", "Delta Technical University", "Computer Science",
     "CS101: Introduction to Programming\nCS320: Machine Learning", "Machine Learning, Data Mining", "Healthcare AI, Open Data"),
    ("Dr. Omar Farouk", "Associate Professor", "omar.farouk@delta.example", "Delta Technical University", "Computer Science",
     "CS210: Data Structures\nCS330: Software Engineering", "Software Engineering, Databases", "Agile Methods, Open Data"),
    ("Dr. Nadia Salem", "Lecturer", "nadia.salem@delta.example", "Delta Technical University", "Electrical Engineering",
     "EE201: Circuits I\nEE340: Embedded Systems", "Embedded Systems, Signal Processing", "IoT, Renewable Energy"),
    ("Dr. Karim Adel", "Assistant Professor", "karim.adel@nile.example", "Nile Science University", "Computer Science",
     "CS101: Introduction to Programming\nCS410: Computer Networks", "Computer Networks, Cybersecurity", "IoT, Cloud Computing"),
    ("Dr. Salma Reda", "Professor", "salma.reda@nile.example", "Nile Science University", "Computer Science",
     "CS320: Machine Learning\nCS450: Natural Language Processing", "Machine Learning, Natural Language Processing", "Arabic NLP, Healthcare AI"),
    ("Dr. Youssef Maher", "Lecturer", "youssef.maher@nile.example", "Nile Science University", "Mathematics",
     "MA101: Calculus I\nMA230: Linear Algebra", "Applied Mathematics, Statistics", "Data Science Education"),
    ("Dr. Hana Mostafa", "Associate Professor", "hana.mostafa@nile.example", "Nile Science University", "Mathematics",
     "MA310: Probability\nMA330: Statistics", "Statistics, Data Mining", "Data Science Education, Open Data"),
    ("Dr. Tarek Ibrahim", "Professor", "tarek.ibrahim@nile.example", "Nile Science University", "Physics",
     "PH101: General Physics\nPH320: Quantum Mechanics", "Quantum Computing, Optics", "Renewable Energy"),
    ("Dr. Mariam Zaki", "Assistant Professor", "mariam.zaki@redsea.example", "Red Sea College of Engineering", "Civil Engineering",
     "CE201: Structural Analysis\nCE340: Coastal Engineering", "Structural Engineering, Coastal Engineering", "Sustainable Construction"),
    ("Dr. Hossam Nabil", "Lecturer", "hossam.nabil@redsea.example", "Red Sea College of Engineering", "Information Systems",
     "IS210: Systems Analysis\nIS330: Databases", "Databases, Business Intelligence", "Cloud Computing, Agile Methods"),
    ("Dr. Rania Gamal", "Associate Professor", "rania.gamal@redsea.example", "Red Sea College of Engineering", "Information Systems",
     "IS410: Information Security\nIS330: Databases", "Cybersecurity, Databases", "Cloud Computing"),
    ("Dr. Amr Sherif", "Lecturer", "amr.sherif@delta.example", "Delta Technical University", "Electrical Engineering",
     "EE301: Control Systems\nEE410: Power Systems", "Control Systems, Power Systems", "Renewable Energy, IoT"),
]


def seed_demo():
    db = get_db()
    if db.execute("SELECT 1 FROM admin LIMIT 1").fetchone():
        return
    AdminModel.create("admin", "admin123", "System Administrator")
    uni_ids, dept_ids = {}, {}
    for name, city, country in UNIVERSITIES:
        uni_ids[name] = UniversityModel.create(name, city, country)
    for uni, depts in DEPARTMENTS.items():
        for d in depts:
            dept_ids[(uni, d)] = DepartmentModel.create(uni_ids[uni], d)
    for name, title, email, uni, dept, courses, expertise, interests in FACULTY:
        FacultyModel.create(_Form(
            full_name=name, academic_title=title, email=email,
            university_id=str(uni_ids[uni]), department_id=str(dept_ids[(uni, dept)]),
            new_courses=courses, new_expertise=expertise, new_interests=interests,
            phone="+20 100 000 0000", office_location="Building A, Room 1" + str(len(email) % 9),
        ))

"""Model layer (the M of MVC): entities + Repository-style data access."""
from .errors import ValidationError
from .admin import AdminModel
from .university import UniversityModel
from .department import DepartmentModel
from .course import CourseModel
from .lookup import ExpertiseModel, InterestModel
from .faculty import FacultyModel
from .search import SearchCriteria, FacultySearchBuilder

__all__ = [
    "ValidationError",
    "AdminModel", "UniversityModel", "DepartmentModel", "CourseModel",
    "ExpertiseModel", "InterestModel", "FacultyModel",
    "SearchCriteria", "FacultySearchBuilder",
]


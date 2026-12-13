"""Module 2 - Public directory: list, profile, search (FR-12..FR-19)."""
from conftest import ids


def test_TC10_visitor_sees_list_without_login(client):
    r = client.get("/")
    assert r.status_code == 200 and b"Laila Hassan" in r.data


def test_TC11_list_is_paginated(client):
    r = client.get("/")
    assert b"Pagination" in r.data            # 12 records, 10 per page
    assert b"Youssef Maher" not in r.data     # last name alphabetically -> page 2
    assert b"Youssef Maher" in client.get("/?page=2").data


def test_TC12_profile_shows_all_details(client):
    r = client.get("/faculty/1")
    for text in (b"Laila Hassan", b"Professor", b"laila.hassan@delta.example",
                 b"CS320", b"Machine Learning", b"Healthcare AI"):
        assert text in r.data


def test_TC13_unknown_profile_404(client):
    assert client.get("/faculty/9999").status_code == 404


def test_TC14_search_by_name_partial_case_insensitive(client):
    r = client.get("/?name=lAiL")
    assert b"Laila Hassan" in r.data and b"Omar Farouk" not in r.data


def test_TC15_filter_by_university(app, client):
    uni, _ = ids(app)
    r = client.get(f"/?university_id={uni['Red Sea College of Engineering']}")
    assert b"Mariam Zaki" in r.data and b"Laila Hassan" not in r.data


def test_TC16_filter_by_department(app, client):
    uni, dept = ids(app)
    d = dept[(uni["Nile Science University"], "Mathematics")]
    r = client.get(f"/?department_id={d}")
    assert b"Youssef Maher" in r.data and b"Karim Adel" not in r.data


def test_TC17_departments_api_limited_to_university(app, client):
    uni, _ = ids(app)
    rows = client.get(f"/api/departments?university_id={uni['Nile Science University']}").get_json()
    assert {r["name"] for r in rows} == {"Computer Science", "Mathematics", "Physics"}


def test_TC18_search_by_course(client):
    r = client.get("/?course=Quantum")
    assert b"Tarek Ibrahim" in r.data and b"Laila Hassan" not in r.data


def test_TC19_search_by_expertise(client):
    r = client.get("/?expertise=cyber")
    assert b"Karim Adel" in r.data and b"Rania Gamal" in r.data and b"Omar Farouk" not in r.data


def test_TC20_search_by_interest(client):
    r = client.get("/?interest=Arabic NLP")
    assert b"Salma Reda" in r.data and b"Laila Hassan" not in r.data


def test_TC21_criteria_are_combined(client):
    r = client.get("/?expertise=Machine Learning&interest=Arabic")
    assert b"Salma Reda" in r.data and b"Laila Hassan" not in r.data


def test_TC22_no_match_message(client):
    assert b"No matching faculty found" in client.get("/?name=zzzzzz").data


def test_TC23_empty_criteria_returns_full_list(client):
    assert b"12 faculty members found" in client.get("/?name=&course=").data


def test_TC24_sql_injection_is_harmless(client):
    r = client.get("/?name=' OR 1=1 --")
    assert r.status_code == 200 and b"No matching faculty found" in r.data


def test_TC25_wildcard_characters_are_escaped(client):
    assert b"No matching faculty found" in client.get("/?name=%25").data

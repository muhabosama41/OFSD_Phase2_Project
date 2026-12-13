# Epics and stories shared by the SRS (Section 15) and jira_import.csv
EPICS = [
 ("OFSD-1","Authentication","Admin login/logout, session timeout, CSRF","UC-01",[
   ("Admin login with username/password","FR-01","High",3),
   ("Admin logout and 15-minute session expiry","FR-02","High",2),
   ("Hash admin passwords and protect forms with CSRF token","NFR-03, NFR-05","High",2)]),
 ("OFSD-2","Faculty management","Add / view / update / delete faculty","UC-02, UC-03",[
   ("Add faculty with university, department and details","FR-03","High",5),
   ("Validate required fields, email format and uniqueness","FR-04","High",3),
   ("Select or create courses, expertise and interests","FR-05","Medium",5),
   ("Paginated admin list and faculty details","FR-06","High",3),
   ("Update faculty (department change clears courses)","FR-07","High",5),
   ("Delete faculty after confirmation","FR-08","High",2)]),
 ("OFSD-3","Universities and departments","Maintain universities and departments","UC-04, UC-05",[
   ("CRUD universities","FR-09","High",3),
   ("CRUD departments of a university","FR-10","High",3),
   ("Block deletion of non-empty university/department","FR-11","High",3)]),
 ("OFSD-4","Public directory and search","Visitor list, profile, search and filters","UC-06, UC-07, UC-08",[
   ("Public paginated faculty list without login","FR-12, FR-13","High",3),
   ("Faculty profile page","FR-14","High",3),
   ("Search by name, university, department","FR-15, FR-16","High",5),
   ("Search by course, expertise, interest and combine criteria","FR-17, FR-18","High",5),
   ("No-match message and clear filters","FR-19","Medium",1)]),
 ("OFSD-5","Design and architecture","Phase 2 design artefacts","SRS Sections 9-11",[
   ("System sequence diagrams and detailed sequence diagrams","-","High",5),
   ("System architecture and design patterns","-","High",3),
   ("MVC implementation class diagram, object and communication diagrams","-","High",5),
   ("Update class diagram and ERD","-","Medium",2)]),
 ("OFSD-6","Front end","HTML + Bootstrap responsive pages","NFR-08, NFR-09",[
   ("Bootstrap layout, navigation and public pages","NFR-09","High",5),
   ("Admin forms and tables","NFR-08","High",5),
   ("Responsive check on desktop and phone","NFR-09","Medium",2)]),
 ("OFSD-7","Testing","Test cases and execution","SRS Section 14",[
   ("Write test case table (template)","-","High",3),
   ("Automate test cases with pytest","-","High",5),
   ("Execute manually and record video","-","High",3)]),
 ("OFSD-8","Documentation and delivery","Poster, README, GitHub","Bonus",[
   ("Project poster for print","-","Medium",3),
   ("README and GitHub repository","-","Medium",2)]),
]

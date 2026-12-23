# This is my CS50 Journey
#### Video Demo:  <URL HERE>

#### Description:

A complementary guide for CS50x students: honest opinions, community-rated difficulty, spoiler-free hints and common traps, and comments for each problem set.
 This project looks forward to help other cs50's students based on my experience as a student of the cs50x 2026; how hard each problem feels, what common traps to avoid, and what other students think. It started as my CS50x final project and as a resource for those who come after me.

##### Impact / Who it helps

- Future CS50x students who want to plan their time.
- The CS50 community looking for a complementary, spoiler-free reference or share their experience.
- Myself, as a portfolio of my learning journey and as my final project.

##### Features

- html created: layout.html, index.html, apology.html, login.html, register.html, week.html, week_10.html
- 10 week pages (one per problem set), generated dynamically from a single template called week.html.
(week_10.html was created because the structure of this page is different than the rest)
- Difficulty votes (1–5) per problem, with real-time averages.
- Pie chart (Chart.js) showing the hardest problem of each set using JavaScript.
- Comments per week (registered users only).
- Problem search by name/slug that redirects to the corresponding week.
- Register / login / logout with hashed passwords.
- Responsive design with Bootstrap and an offcanvas sidebar.
- Navbar at the top and sidebar (both are parts of the layout for having them in every html opened by the user)

##### Tech Stack

- **Backend:** Flask, Jinja2, Flask-Session
- **Database:** SQLite (5 tables: users, weeks, problems, votes, comments)
- **Frontend:** Bootstrap 5, Chart.js, custom CSS
- **Security:** Werkzeug password hashing, `login_required`, vote validation

##### Database Schema

- `users` — id, username (unique), hash, created_at
- `weeks` — id, number (unique), title
- `problems` — id, week_id (FK), slug (unique), name, type, language, traps, hints, official_url
- `votes` — id, user_id (FK), problem_id (FK), rating (1–5), created_at, UNIQUE(user_id, problem_id)
- `comments` — id, week_id (FK), user_id (FK), body, created_at

##### How to Run Locally

```bash
pip install -r requirements.txt
flask run --debug 

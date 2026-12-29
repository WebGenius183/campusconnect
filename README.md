# CampusConnect

CampusConnect helps students find their community and build meaningful networks on campus. Students post short updates, reply to each other, repost what they like, and follow the people worth keeping up with. The app keeps things focused on campus life instead of mixing students into general social media noise.

## System Architecture

The application is a server-rendered Django app. Pages are built on the server from records in PostgreSQL, and uploaded photos and videos are stored on Cloudinary instead of the app server. That split matters: a post row in the database holds only a few hundred bytes of text and media URLs, while the actual image or video payload goes to Cloudinary, so feed pages stay light and the app server never has to serve multi-megabyte files.

Cloudinary also handles the resizing work through URL transformations. Feeds request images capped at 1000px wide with automatic format and quality, avatars request a 200x200 face-cropped square, and videos get a poster image generated from their first frame so the browser has something to show before playback starts.

```mermaid
flowchart LR
    Client["Web Browser"]
    Server["Django App"]
    DB[("PostgreSQL")]
    Media["Cloudinary Media"]

    Client -- "Page Requests" --> Server
    Server -- "Query and Save" --> DB
    DB -- "Records" --> Server
    Server -- "Upload Photos and Videos" --> Media
    Media -- "Hosted Media URLs" --> Server
    Server -- "Rendered HTML" --> Client

    style Client fill:#1e1b4b,stroke:#6366f1,stroke-width:2px,color:#fff
    style Server fill:#2e1065,stroke:#8b5cf6,stroke-width:2px,color:#fff
    style DB fill:#0f172a,stroke:#3b82f6,stroke-width:2px,color:#fff
    style Media fill:#451a03,stroke:#f59e0b,stroke-width:2px,color:#fff
```

## Features

### Three Feed Tabs

The timeline at `/feeds/` gives students three ways to read: For You, Following, and Campus.

For You is a shuffled list of every top-level post. Following is built from the people a student follows plus their own posts, and it pulls in reposts from that circle too. Campus narrows the feed to posts from the student's own university.

The Following feed is the interesting one. Instead of sorting by the original post date, it works out an activity time for each post, which is whichever is newer: when the post was written, or when someone in the student's circle last reposted it. A repost from an hour ago rises above a post from yesterday. Two levels of subqueries do this in the database, so it is one ordered query rather than sorting in Python.

```mermaid
sequenceDiagram
    actor Student
    participant Server
    participant DB as Database

    Student->>Server: Open Following tab
    Server->>DB: Fetch posts and reposts from followed accounts
    DB->>Server: Return posts with latest repost time
    Server->>Server: Order by newest activity
    Server->>Student: Render merged feed
```

### Posts with Photos or Video

Students can attach up to 4 photos at 5 MB each, or one video up to 30 MB in MP4, MOV, or WebM. Those limits are enforced in the post form, and the video check does not trust the filename alone: it reads the first bytes of the file and looks for the MP4/MOV or WebM signature, which rejects a renamed text file or an executable.

Photos and video are mutually exclusive. A post can carry text only, text plus photos, or text plus one video, and trying to send both gives a validation error. A reply can attach media the same way, and the upload happens inside a database transaction so a failed save does not leave orphaned media rows.

```mermaid
sequenceDiagram
    actor Student
    participant Server
    participant Media as Cloudinary
    participant DB as Database

    Student->>Server: Submit post with photos or video
    Server->>Server: Validate count, size and file signature
    Server->>Media: Store the files
    Media->>Server: Return hosted URLs
    Server->>DB: Save post and media records
    Server->>Student: Show the post in the feed
```

### Likes, Reposts, Replies, and Notifications

Every post has reply, repost, like, and share actions. Like and repost are toggles: one row per user and post, enforced by a unique constraint, so a double tap cannot count twice. The buttons post without a full page reload, and the count animates before the request returns, then rolls back if the request fails. Without JavaScript the same forms still work and redirect back to the page the student came from.

Replies are just posts with a parent, so a reply gets its own likes, reposts, and media. Replying, liking, or reposting notifies the author, but a person never gets a notification for their own action.

```mermaid
sequenceDiagram
    actor Student
    participant Server
    participant DB as Database

    Student->>Server: Like or repost a post
    Server->>DB: Save the interaction
    Server->>DB: Create notification for the author
    Server->>Student: Update button state and count
```

The notifications page at `/feeds/notifications/` lists likes, replies, reposts, and follows, 30 at a time, with a snippet of the post involved. Opening the page marks the visible notifications as read. A small unread counter shows in the sidebar and the mobile nav, and it refreshes itself every 60 seconds from `/feeds/notifications/unread-count/`.

### Profiles, Universities, and Following

Each account gets a profile automatically when it is created. Profiles hold a display name, a 160 character bio, an avatar, a department, and a university. The university is a foreign key to a table of Nigerian tertiary institutions, and edition requires picking one. A management command seeds the table with a long list of universities, polytechnics, and colleges of education across the country, each with a short name and state, run with the following command.

```bash
python manage.py seed_universities
```

Following is a self-referencing relation with a unique constraint and a check constraint that blocks following yourself. Profile pages list the student's own posts and their reposts together, ordered by whichever happened last, and paginate 10 at a time. Followers and following each get their own list page, and follow buttons work both as a plain form post and as a no-reload request that returns the new follower count as JSON.

### Search

The search page at `/search/` covers people and posts in one query with two tabs. People matching uses username, first name, last name, display name, and university name. Posts matching uses body text and the author's username, first and last names, and display name. Both tabs show result counts, paginate, and carry follow buttons so a student can follow someone straight from the results.

A "Who to follow" card in the right sidebar suggests up to 3 accounts the student is not following yet, ranked by follower count and then by sign up date, so active accounts surface first.

### Accounts and Sessions

Signup takes a username and a unique email, with the email checked case-insensitively so no two accounts can share one. New accounts land on the profile edit page to fill in a university and department. Login and logout use Django's built-in views, and pages that need an account redirect to `/accounts/login/` and back again afterwards.

## Technologies Used

| Technology | Purpose |
| :--- | :--- |
| [Python](https://www.python.org/) | Core programming language |
| [Django](https://www.djangoproject.com/) | Web framework, ORM, auth, and templates |
| [PostgreSQL](https://www.postgresql.org/) | Primary database, connected through `psycopg` |
| [Cloudinary](https://cloudinary.com/) | Storage for post images, videos, and avatars |
| [WhiteNoise](https://whitenoise.readthedocs.io/) | Static file serving and compression |
| [python-dotenv](https://github.com/theskumar/python-dotenv) | Loading environment variables from a `.env` file |
| [django-debug-toolbar](https://django-debug-toolbar.readthedocs.io/) | Query and request inspection in development |
| [HTML/CSS](https://developer.mozilla.org/en-US/docs/Web) | Frontend structure and styling |
| [ASGI/WSGI](https://asgi.readthedocs.io/) | Server interface standards |

## Usage

To run the project locally, ensure you have Python and a PostgreSQL database available.

1. Install the required dependencies:

```bash
pip install -r requirements.txt
```

2. Create a `.env` file in the project root. The settings module reads these values at startup:

```bash
DATABASE_URL=postgres://user:password@localhost:5432/campusconnect
CLOUDINARY_CLOUD_NAME=your_cloud_name
CLOUDINARY_API_KEY=your_api_key
CLOUDINARY_API_SECRET=your_api_secret
SECRET_KEY=your-secret-key
DEBUG=True
```

3. Apply database migrations:

```bash
python manage.py migrate
```

4. Load the list of Nigerian tertiary institutions:

```bash
python manage.py seed_universities
```

5. Start the development server:

```bash
python manage.py runserver
```

6. Open your browser and navigate to `http://127.0.0.1:8000`. The landing page is at `/`, the feed at `/feeds/`, search at `/search/`, accounts under `/accounts/`, and the Django admin at `/admin/`.

## Contributing

Contributions are welcome. Please feel free to submit a Pull Request. For more details, check out the [Contribution Guide](./CONTRIBUTING.md) if available.

## Author Info

- X: [https://x.com/just_mr_ray](https://x.com/just_mr_ray)

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Django](https://img.shields.io/badge/Django-092E20?style=for-the-badge&logo=django&logoColor=white)](https://www.djangoproject.com/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)

[![Readme was generated by Dokugen](https://img.shields.io/badge/Readme%20was%20generated%20by-Dokugen-brightgreen)](https://dokugen.samueltuoyo.com)
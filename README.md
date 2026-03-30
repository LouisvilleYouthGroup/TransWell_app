# Purpose

This is the backend API for the **TransWell** application. It serves as a RESTful interface, providing JSON data to the frontend mobile or web app.

# Installation

## Local (Development)

For local development, it is highly recommended to use a Python virtual environment (`venv`) to isolate dependencies.

1. **Clone the repository and enter the directory**:
    
    Bash

    ```
    git clone <repo-url>
    cd TransWell_api
    ```
    
2. **Create a virtual environment**:
    
    - **Windows**: `python -m venv venv`
    - **macOS/Linux**: `python3 -m venv venv`
        
3. **Activate the virtual environment**:
    
    - **Windows**: `.\venv\Scripts\activate`
    - **macOS/Linux**: `source venv/bin/activate`
        
4. **Install dependencies**:
    
    Bash
    
    ```
    pip install -r requirements.txt
    ```
    
5. **Run migrations and start the server**:
    
    Bash
    
    ```
    python manage.py migrate
    python manage.py runserver
    ```
    
    _Access the dev API at `http://127.0.0.1:8000/`._
    

## Docker

The project uses a containerized architecture with **Django (Daphne/ASGI)**, **Postgres**, **Redis**, and **Nginx**. In `settings.py`, ensure you have toggled the variables for `ALLOWED_HOSTS`, `DEBUG`, and `SECRET_KEY` as needed for your environment.

### 1. Environment Configuration

Create a `.env` file in the project root. This file is ignored by git but required by Docker:

Code snippet

```
DJANGO_SECRET_KEY=your_secret_key
DEBUG=True
DJANGO_LOGLEVEL=info
DJANGO_ALLOWED_HOSTS=localhost,api.transconnect.art,nginx,web
DATABASE_ENGINE=postgresql_psycopg2
DATABASE_NAME=dockerdjango
DATABASE_USERNAME=dbuser
DATABASE_PASSWORD=whatabadpassword
DATABASE_HOST=db
DATABASE_PORT=5432
```

### 2. Running the Containers

We use separate compose files located in the `docker-compose/` directory depending on server needs.
Simply copy the version you want to the project base folder and run the deploy.sh script. 

Bash

```
cp docker-compose/{env}-docker-compose.yml ./docker-compose.yml
./deploy.sh
```

> **Note:** Ensure the `traefik_default` external network exists (`docker network create traefik_default`) before running the production command.

### 3. Management Commands

To initialize the database or collect static files while the containers are running:

Bash

```
# Run migrations
docker compose -f docker-compose/prod-docker-compose.yml exec web python manage.py migrate

# Collect static files
docker compose -f docker-compose/prod-docker-compose.yml exec web python manage.py collectstatic --noinput
```

# Architecture Details

- **Reverse Proxy**: Traefik (Prod) handles SSL; Nginx serves static/media files.
- **Volumes**:
    - `./staticfiles` and `./media_data` are shared between Django and Nginx for serving assets.
    - `./postgres_data` ensures database persistence on the host machine.

# Usage

This API can be used for pulling the following resources.

## API Calls
Assumptions:
- The live API is at **https://api.transconnect.art**. 
- **xxxxx** is a valid token received from either the signup or login route. 
- All data in the Examples is mock.

### Valid Routes
Here is the updated table, including the new endpoint for getting active conversations.

| Feature | HTTP Method | URL | Headers | Body/Query | Description |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **User Sign Up** | `POST` | `/api/signup/` | `Content-Type: application/json` | JSON object with `username`, `password`, `password2`, `email`, `city`, `flair`, `status_message` | Register a new user and receive a token. |
| **User Login** | `POST` | `/api/login/` | `Content-Type: application/json` | JSON object with `username`, `password` | Authenticate a user to receive a token. |
| **Get User Profile** | `GET` | `/api/profile/` | `Content-Type: application/json`, `Authorization: token xxxxx` | None | Get details about the authenticated user's profile. |
| **Update User Profile** | `PATCH` | `/api/profile/` | `Content-Type: application/json`, `Authorization: token xxxxx` | Partial JSON object with fields like `city`, `flair`, `status_message`, etc. | Update fields on the authenticated user's profile (username/password excluded). |
| **Get All Users** | `GET` | `/api/users/` | `Content-Type: application/json`, `Authorization: token xxxxx` | None | Get a basic list of all users. |
| **Search for New Friends** | `GET` | `/api/friends/search/` | `Content-Type: application/json`, `Authorization: token xxxxx` | Query parameter `?q={query}` (e.g., `?q=maddie`) | Search for users who are not current friends or in a pending request. |
| **Send Friend Request** | `POST` | `/api/friends/requests/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `username` of the recipient | Send a friend request to a user. |
| **List Pending Requests** | `GET` | `/api/friends/requests/` | `Content-Type: application/json`, `Authorization: token xxxxx` | None | Get a list of all pending friend requests received by the authenticated user. |
| **Accept/Decline Friend Request** | `PATCH` | `/api/friends/requests/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `username` of the sender and `action` (either `"accept"` or `"decline"`) | Accept or decline a received friend request. |
| **Create Resource** | `POST` | `/api/resources/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `name`, `type`, `url`, `public`, `description`, `provider`, `tags` | Create a new resource. |
| **Get All Resources** | `GET` | `/api/resources/` | `Content-Type: application/json`, `Authorization: token xxxxx` | None | Get a list of all resources (user's private and all public resources). |
| **Get Resource by ID** | `GET` | `/api/resources/{id}` | `Content-Type: application/json`, `Authorization: token xxxxx` | None (ID in URL path) | Get a specific resource by its ID. |
| **Create Post** | `POST` | `/api/posts/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `title`, `body`, `emoji`, `status_message`, `public` | Create a new post. |
| **Get All Posts** | `GET` | `/api/posts/` | `Content-Type: application/json`, `Authorization: token xxxxx` | None | Get a list of all posts (user's private and all public posts). |
| **Get Post by ID** | `GET` | `/api/posts/{id}` | `Content-Type: application/json`, `Authorization: token xxxxx` | None (ID in URL path) | Get a specific post by its ID. |
| **Create Message** | `POST` | `/api/messages/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `recipient` (ID) and `content` | Send a new direct message to a user. |
| **Get All Messages** | `GET` | `/api/messages/` | `Content-Type: application/json`, `Authorization: token xxxxx` | None | Get a list of all messages involving the authenticated user. |
| **Get Message by ID** | `GET` | `/api/messages/{id}` | `Content-Type: application/json`, `Authorization: token xxxxx` | None (ID in URL path) | Get a specific message by its ID. |
| **Get Messages Between Users** | `GET` | `/api/messages/messages_between/` | `Authorization: token xxxxx` | Query parameter `?user_id={user_id}` | Get the message history between the authenticated user and another user ID. |
| **Get Active Conversations** | `GET` | `/api/messages/active_conversations/` | `Authorization: token xxxxx` | None | Get a list of all users the authenticated user has active conversations with. |
| **Create Group** | `POST` | `/api/groups/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `name`, `description`, `avatarUrl` | Create a new public group. |
| **Get All Groups** | `GET` | `/api/groups/` | `Authorization: token xxxxx` | None | Get a list of all public groups. |
| **Get Group by ID** | `GET` | `/api/groups/{id}/` | `Authorization: token xxxxx` | None (ID in URL path) | Get a specific group by its ID. |
| **Get All Comments (Optional)** | `GET` | `/api/comments/` | `Authorization: token xxxxx` | None | Get a list of all comments (primarily for testing/admin). |
| **Create Comment on Post** | `POST` | `/api/comments/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `post` (ID), `content`, and optional `public` | Create a new comment on a specific post. |
| **Get Comment by ID** | `GET` | `/api/comments/{id}/` | `Authorization: token xxxxx` | None (ID in URL path) | Get a specific comment by its ID. |
| **Update Comment** | `PATCH` | `/api/comments/{id}/` | `Content-Type: application/json`, `Authorization: token xxxxx` | Partial JSON object with fields like `content` | Partially update a specific comment (requires user to be the owner). |
| **Delete Comment** | `DELETE` | `/api/comments/{id}/` | `Authorization: token xxxxx` | None (ID in URL path) | Delete a specific comment (requires user to be the owner). |
| **Admin Send Notification** | `POST` | `/api/admin/notifications/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `title`, `body`, `audience`, `priority`, optional `recipient_ids` | Admin: compose and send a notification to users. |
| **Admin List Notifications** | `GET` | `/api/admin/notifications/` | `Authorization: token xxxxx` | None | Admin: list all sent notifications with read stats. |
| **Admin Preview Recipients** | `POST` | `/api/admin/notifications/preview/` | `Content-Type: application/json`, `Authorization: token xxxxx` | JSON object with `audience`, optional `recipient_ids` | Admin: preview how many users will receive a notification. |
| **Admin User Types** | `GET` | `/api/admin/notifications/user-types/` | `Authorization: token xxxxx` | None | Admin: get user types and counts for targeting. |
| **My Notifications** | `GET` | `/api/notifications/` | `Authorization: token xxxxx` | None | Get the authenticated user's notification inbox. |
| **Unread Count** | `GET` | `/api/notifications/unread-count/` | `Authorization: token xxxxx` | None | Get the count of unread notifications. |
| **Mark Read** | `POST` | `/api/notifications/{id}/read/` | `Authorization: token xxxxx` | None | Mark a single notification as read. |
| **Mark All Read** | `POST` | `/api/notifications/read-all/` | `Authorization: token xxxxx` | None | Mark all notifications as read. |
| **Beta Feedback** | `GET` | `/feedback/` | None | None | Floating beta feedback form page. |

### Users

<details>
<summary>
Users Endpoints
</summary>

#### Sign Up Example
To sign up send a post request with the following data:
```
POST https://api.transconnect.art/api/signup/ 
Content-Type: application/json

{ 
    "username": "Kasey", 
    "password": "Pass1234!", 
    "password2": "Pass1234!", 
    "email": "kasey@mail.com", 
    "city": "Louisville", 
    "flair": "She/Her", 
    "status_message": "a message" 
}
```
On Success you will get a response:
```
{
  "message": "User registered successfully!",
  "token": "xxxxxx"
}
```
#### Login Example
To login send a post request with the following data:
```
POST https://api.transconnect.art/api/login/
Content-Type: application/json

{ "username": "pmaxwell", "password": "notareallpassword" }
```
#### Details Example
To get the details about an authenticated user use the following:
```
GET https://api.transconnect.art/api/profile/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Update
To get the details about an authenticated user use the following:
```
PATCH https://api.transconnect.art/api/profile/
Content-Type: application/json 
Authorization: token xxxxx

{ "city": "new city" }
```
Note that in this case the json can be partial. The Username cannot be changed and the password cannot be changed here. 

#### Get All Users
To get a basic list of all users:
```
GET https://api.transconnect.art/api/users/
Content-Type: application/json 
Authorization: token xxxxx
```
</details>
</br>

### Friends
This section details how to manage friendship requests and search for new friends. A friendship requires mutual acceptance.

<details>
<summary>
Friend Endpoints
</summary>

#### Search for New Friends Example
Search for users who are not currently your friend and are not involved in a pending request.
```
GET https://api.transconnect.art/api/friends/search/?q=maddie
Content-Type: application/json 
Authorization: token xxxxx
```
On Success you will get a list of users matching the query:
```json
[
    {
        "id": 2,
        "username": "maddie",
        "city": "Lexington",
        "profile_pic": null
    },
    {
        "id": 5,
        "username": "maddiemay",
        "city": "Covington",
        "profile_pic": null
    }
]
```

#### Send Friend Request Example
Send a friend request to a user by their username.
```
POST https://api.transconnect.art/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx

{ "username": "maddie" }
```
On Success you will get a response:
```json
{
    "detail": "Friend request sent to maddie."
}
```

#### List Pending Requests Example
Get a list of all pending friend requests you have received.
```
GET https://api.transconnect.art/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx
```
Example Success Response (assuming 'maddie' sent you a request):

```json
[
    {
        "id": 10,
        "from_user": 2,
        "to_user": 1,
        "from_username": "maddie",
        "to_username": "Kasey",
        "status": "pending",
        "created_at": "2025-09-25T14:00:00Z"
    }
]
```

#### Accept/Decline Request Example
To accept or decline a request you received, use a PATCH request with the sender's username and the desired action.

Accept Request
```
PATCH https://api.transconnect.art/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx

{ 
    "username": "maddie", 
    "action": "accept" 
}
```
Decline Request
```
PATCH https://api.transconnect.art/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx

{ 
    "username": "maddie", 
    "action": "decline" 
}
```
If accepted, the response will be:

```json
{
    "detail": "Friend request from maddie accepted."
}
```
If declined, the response will be a `204 No Content` status.

</details>
</br>

### Resources
Resources belong to a user that created them and are private by default. Listing all resources will only show your own resources and resources other people have made public. 
<details>
<summary>
Resource Endpoints
</summary>

All actions for Resources can be called from the same API URL; the type can change from POST, PATCH, GET and DELETE.

#### Create Example
```
POST https://api.transconnect.art/api/resources/
Content-Type: application/json 
Authorization: token xxxxx

{
    "name": "My Private Document Link",
    "type": "Document",
    "url": "https://example.com/private-doc-123",
    "public": false,
    "description": "A private document for internal use.",
    "provider": "Internal Team",
    "tags": ["documentation", "private", "internal"]
}
```
#### Get All
```
GET https://api.transconnect.art/api/resources/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get by ID
```
GET https://api.transconnect.art/api/resources/{id}
Content-Type: application/json 
Authorization: token xxxxx
```

</details>
</br>

### Posts
Posts belong to a user that created them and are private by default. Listing all posts will only show your own posts and posts other people have made public. 
<details>

<summary>
Post Endpoints
</summary>

#### Create Example
```
POST https://api.transconnect.art/api/posts/
Content-Type: application/json 
Authorization: token xxxxx

{
    "title": "My Private Blog Post",
    "body": "What a lot of text in this post I have here.",
    "emoji": ":(",
    "status_message": "This sure is a status",
    "public": false
}
```

#### Get All
```
GET https://api.transconnect.art/api/posts/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get by ID
```
GET https://api.transconnect.art/api/posts/{id}
Content-Type: application/json 
Authorization: token xxxxx
```
</details>
</br>

### Messages
Messages are between users. They can be retrieved by specific ID only if the sender or recipient is the authenticated party.

<details>

<summary>
Message Endpoints
</summary>

#### Create Example
```
POST https://api.transconnect.art/api/messages/
Content-Type: application/json 
Authorization: token xxxxx

{
    "recipient": 1,
    "content": "Hello, this is a test message from me!"
}
```

#### Get All
```
GET https://api.transconnect.art/api/messages/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get by ID
```
GET https://api.transconnect.art/api/messages/{id}
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get Messages Between Users by user_id
```
GET https://api.transconnect.art/api/messages/messages_between/?user_id={user_id}
Authorization: token xxxxx
```

Example output:
```json
[
  {
    "id": 1,
    "sender": {
      "id": 1,
      "username": "pmaxwell"
    },
    "recipient": {
      "id": 2,
      "username": "maddie"
    },
    "content": "Hi girl!",
    "timestamp": "2025-09-15T19:12:30.273609-05:00",
    "is_read": false
  },
  {
    "id": 2,
    "sender": {
      "id": 2,
      "username": "maddie"
    },
    "recipient": {
      "id": 1,
      "username": "pmaxwell"
    },
    "content": "What's going on?",
    "timestamp": "2025-09-15T19:25:41.081646-05:00",
    "is_read": true
  }
]
```

#### Get Active Conversations Between Users
```
GET https://api.transconnect.art/api/messages/active_conversations/
Authorization: token xxxxx
```

Example output:
```json
[
    {"id": 2, "username": "alice"},
    {"id": 5, "username": "bob"}
]
```

</details>
</br>

### Groups
Groups are created by users and can be joined by anyone, but only the creator and admins can update or delete them. All groups are public.

<details>
<summary>
Group Endpoints
</summary>

All actions for Groups can be called from the same API URL; the type can change between POST, PATCH, GET, and DELETE.

#### Create Example
```
POST https://api.transconnect.art/api/groups/
Content-Type: application/json
Authorization: token xxxxx

{
    "name": "Gardening Club",
    "description": "A group for sharing tips on gardening.",
    "avatarUrl": "https://example.com/avatars/gardening.png"
}
```
#### Get All
```
GET https://api.transconnect.art/api/groups/
Authorization: token xxxxx
```
#### Get by ID
```
GET https://api.transconnect.art/api/groups/{id}/
Authorization: token xxxxx
```

</details>
</br>

### Notifications (Admin)
Admin users can compose and send targeted notifications to users, with audience subdivision by user type.

<details>
<summary>
Admin Notification Endpoints
</summary>

#### Send Notification
```
POST https://api.transconnect.art/api/admin/notifications/
Content-Type: application/json
Authorization: token xxxxx

{
    "title": "Welcome to the beta!",
    "body": "Thanks for testing TransWell. Please share your feedback!",
    "audience": "all",
    "priority": "normal"
}
```
Audience options: `all`, `user`, `org`, `admin`, `custom`

For custom audience, include `recipient_ids`:
```json
{
    "title": "Special Update",
    "body": "This is just for selected users.",
    "audience": "custom",
    "priority": "high",
    "recipient_ids": [1, 5, 12]
}
```

#### Preview Recipients
```
POST https://api.transconnect.art/api/admin/notifications/preview/
Content-Type: application/json
Authorization: token xxxxx

{ "audience": "org" }
```

#### List User Types
```
GET https://api.transconnect.art/api/admin/notifications/user-types/
Authorization: token xxxxx
```

</details>
</br>

### Notifications (User)
Authenticated users receive and manage their notification inbox.

<details>
<summary>
User Notification Endpoints
</summary>

#### Get My Notifications
```
GET https://api.transconnect.art/api/notifications/
Authorization: token xxxxx
```

#### Get Unread Count
```
GET https://api.transconnect.art/api/notifications/unread-count/
Authorization: token xxxxx
```

#### Mark One as Read
```
POST https://api.transconnect.art/api/notifications/{id}/read/
Authorization: token xxxxx
```

#### Mark All as Read
```
POST https://api.transconnect.art/api/notifications/read-all/
Authorization: token xxxxx
```

</details>
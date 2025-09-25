# Purpose

This is an API application made to use with Trans Connect KY app. This is the backend of that app and provides JSON back to the app. 

# Installation
## Local
Manually install the dependencies listed in requirements.txt and run the application with the command `python manage.py runserver` This is for dev only.
## Docker
In transconnectky_app/settings.py switched the commended out sections of the following variables: ALLOWED_HOSTS, DEBUG, SECRET_KEY.

create a local .env in the same directory as the Dockerfile and docker-compose.yml with the following:
```
DJANGO_SECRET_KEY=your_secret_key
DEBUG=True
DJANGO_LOGLEVEL=info
DJANGO_ALLOWED_HOSTS=localhost
DATABASE_ENGINE=postgresql_psycopg2
DATABASE_NAME=dockerdjango
DATABASE_USERNAME=dbuser
DATABASE_PASSWORD=whatabadpassword
DATABASE_HOST=db
DATABASE_PORT=5432
```
This can be used for dev or prod base don the settings. 

# Useage

This API can be used for pulling the following resrouces

## API Calls
Assumptions:
- **transconnectky** is switched out for a live URL for the service. 
- **xxxxx** is a valid token recieved from either the signup or login route. 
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
### Users

<details>
<summary>
Users Endpoints
</summary>

#### Sign Up Example
To sign up send a post request with the following data:
```
POST http://transconnectky/api/signup/ 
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
POST http://transconnectky/api/login/
Content-Type: application/json

{ "username": "pmaxwell", "password": "notareallpassword" }
```
#### Details Example
To get the details about an authenticated user use the following:
```
GET http://transconnectky/api/profile/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Update
To get the details about an authenticated user use the following:
```
PATCH http://transconnectky/api/profile/
Content-Type: application/json 
Authorization: token xxxxx

{ "city": "new city" }
```
Note that in this case the json can be partial. The Username cannot be changed and the password cannot be changed here. 

#### Get All Users
To get a basic list of all users:
```
GET http://transconnectky/api/users/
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
GET http://transconnectky/api/friends/search/?q=maddie
Content-Type: application/json 
Authorization: token xxxxx
```
On Success you will get a list of users matching the query:
```
JSON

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
POST http://transconnectky/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx

{ "username": "maddie" }
```
On Success you will get a response:
```
JSON

{
    "detail": "Friend request sent to maddie."
}
```

#### List Pending Requests Example
Get a list of all pending friend requests you have received.
```
GET http://transconnectky/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx
```
Example Success Response (assuming 'maddie' sent you a request):

JSON
```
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
PATCH http://transconnectky/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx

{ 
    "username": "maddie", 
    "action": "accept" 
}
```
Decline Request
```
PATCH http://transconnectky/api/friends/requests/
Content-Type: application/json 
Authorization: token xxxxx

{ 
    "username": "maddie", 
    "action": "decline" 
}
```
If accepted, the response will be:

JSON
```
{
    "detail": "Friend request from maddie accepted."
}
```
If declined, the response will be a `204 No Content` status.

</details>
</br>

### Resrouces
Resrouces belong to a user that created them and are private by default listing all resrouces will only show your own resrouces and resrouces other people have made public. 
<details>
<summary>
Resrouce Endpoints
</summary>

All actons for Resources can be called from the same API URL the type can change from POST, PATCH, GET and DELETE

#### Create Example
```
POST http://transconnectky/api/resources/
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
GET http://transconnectky/api/resources/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get by ID
```
GET http://transconnectky/api/resources/{id}
Content-Type: application/json 
Authorization: token xxxxx
```

</details>
</br>

### Posts
Posts belong to a user that created them and are private by default listing all posts will only show your own posts and posts other people have made public. 
<details>

<summary>
Post Endpoints
</summary>

#### Create Example
```
POST http://transconnectky/api/posts/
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
GET http://transconnectky/api/posts/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get by ID
```
GET http://transconnectky/api/posts/{id}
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
POST http://transconnectky/api/messages/
Content-Type: application/json 
Authorization: token xxxxx

{
    "recipient": 1,
    "content": "Hello, this is a test message from me!"
}
```

#### Get All
```
GET http://transconnectky/api/messages/
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get by ID
```
GET http://transconnectky/api/messages/{id}
Content-Type: application/json 
Authorization: token xxxxx
```

#### Get Messages Between Users by user_id
```
GET http://transconnectky/api/messages/messages_between/?user_id={user_id}
Authorization: token xxxxx
```

Example output:
``` json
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
GET http://transconnectky/api/messages/active_conversations/
Authorization: token xxxxx
```

Example output:
``` json
[
    {"id": 2, "username": "alice"},
    {"id": 5, "username": "bob"},
    // ... more users
]
```

</details>
</br>

Groups are created by users and can be joined by anyone, but only the creator and admins can update or delete them. All groups are public.

<details>
<summary>
Group Endpoints
</summary>

All actions for Groups can be called from the same API URL; the type can change between POST, PATCH, GET, and DELETE.

#### Create Example
```
POST http://127.0.0.1:8000/api/groups/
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
GET http://127.0.0.1:8000/api/groups/
Authorization: token xxxxx
```
#### Get by ID
```
GET http://127.0.0.1:8000/api/groups/{id}/
Authorization: token xxxxx
```

</details>
</br>
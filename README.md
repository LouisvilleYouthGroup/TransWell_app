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
- /api/signup/
- /api/login/
- /api/profile/
- /api/resources/
- /api/posts/
- /api/comments/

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
GET http://127.0.0.1:8000/api/messages/messages_between/?user_id={user_id}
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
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
    "name": "My Public Blog Post",
    "type": "Blog",
    "url": "https://example.com/blog1",
    "public": true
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
Authorization: token 0c12ae0d159bdd154d80a8aead755e5a1c2afe80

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


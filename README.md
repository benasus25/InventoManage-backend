# InventoManage-backend

To watch the video demonstration of the working of Invento manage, click on this link - https://www.youtube.com/watch?v=cKObvfweFUU

Features of this Inventory Management App

- Perform CRUD operations on the inventory items.
= Integrated barcode scanner.
- Display of items update history.
- Display of sales records (based on time range).
- User login and authorization on multiple user levels.

Attached below are some of the screenshots from the app.

![image](https://user-images.githubusercontent.com/56232533/126057437-119a0283-15ee-4284-b478-469b37c5bf3c.png)

![image](https://user-images.githubusercontent.com/56232533/126057458-b5074789-f4ad-4770-b95d-1b03b7f8aa99.png)

![image](https://user-images.githubusercontent.com/56232533/126057467-47ed4be3-aae1-4ad3-ab22-7fe081e42196.png)

## Running it locally

The API needs Python with Django, Django REST framework and django-cors-headers. The project was created with Django 3.0.7, and there is no `requirements.txt`.

```bash
pip install django djangorestframework django-cors-headers
cd backend
cp .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Paste the printed value into `.env` as `DJANGO_SECRET_KEY`, then start the server from the `backend` folder:

```bash
python manage.py migrate
python manage.py runserver
```

| Variable | What it does |
| --- | --- |
| `DJANGO_SECRET_KEY` | Required. The server doesn't start without it. |
| `DJANGO_DEBUG` | `True` for local development. Off when it isn't set. |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names. Defaults to `localhost,127.0.0.1`, so add your domain when you deploy. |

## Signing in to the API

Every API request needs a signed-in user. Without one, the server answers `401 Unauthorized`.

There is no public sign-up. Create the first user from the `backend` folder, then add more at <http://localhost:8000/admin/>:

```bash
python manage.py createsuperuser
```

Post the username and password to `/login/` to get a token:

```bash
curl -X POST http://localhost:8000/login/ -d "username=YOUR_USERNAME" -d "password=YOUR_PASSWORD"
```

Send that token with every request:

```bash
curl http://localhost:8000/item/ -H "Authorization: Token YOUR_TOKEN"
```

A token works until someone deletes it in the admin, so treat it like a password, and use HTTPS when the server is online. Every signed-in user can read, change and delete all items.

| Method and path | What it does |
| --- | --- |
| `POST /login/` | Get a token. The only request that needs no token. |
| `GET /item/` | List items. Add `?product_id=` to search by product ID. |
| `POST /item/` | Add an item |
| `DELETE /item/` | Delete all items |
| `GET /item/<product_id>/` | Get one item |
| `PUT /item/<product_id>/` | Change an item |
| `DELETE /item/<product_id>/` | Delete an item |
| `GET /updates/` | List the changes to items, newest first |

Run the tests with `python manage.py test`.

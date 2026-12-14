[![Main Foodgram workflow](https://github.com/MrFR0D0/foodgram/actions/workflows/main.yml/badge.svg)](https://github.com/MrFR0D0/foodgram/actions/workflows/main.yml)

# Foodgram: A Platform for Your Recipes

🇬🇧 English · [🇷🇺 Русский](README.ru.md)

**Foodgram** is a full-featured web service where users publish their recipes, follow other authors, add recipes to favorites and build a shopping list from the dishes they have chosen.

> **Note:**
> If you don't want to run the project locally, you can explore its static version hosted on GitHub Pages:
>
> **[View the static version of Foodgram](https://mrfr0d0.github.io/foodgram/)**

---

## 🚀 Key Features

- **Creating and publishing recipes:** a convenient interface for adding recipes with ingredients, tags and cooking time.
- **Subscriptions:** follow your favorite authors and get their new recipes in your feed.
- **Shopping list:** automatically build a list of the products needed to cook one or several dishes. The list can be downloaded as a `.txt` file.
- **Favorites:** save the recipes you like so they are always at hand.
- **Advanced filtering:** search recipes by author, tags and other parameters.

---

## 🛠️ Technologies

| Category | Technology |
|---|---|
| **Backend** | Python, Django, Django REST Framework, Gunicorn |
| **Frontend** | JavaScript, React |
| **Database** | PostgreSQL |
| **Infrastructure** | Docker, Docker Compose, Nginx |
| **CI/CD** | GitHub Actions |

---

## 🏛️ Project Architecture

```mermaid
graph TD
    user["User<br>External Actor"]

    subgraph proxy ["Reverse Proxy<br>Nginx"]
        nginx_config["Nginx Configuration<br>Nginx"]
    end

    subgraph frontend ["Frontend Application<br>React.js"]
        main_app["Main Application<br>React.js"]
        api_client["API Client<br>JavaScript"]
        ui_components["UI Components<br>React.js"]
        app_pages["Application Pages<br>React.js"]
        context_providers["Context Providers<br>React.js"]
        frontend_utils["Frontend Utilities<br>JavaScript"]

        main_app -->|sends API requests via| api_client
        main_app -->|uses| ui_components
        main_app -->|navigates to| app_pages
        main_app -->|provides context via| context_providers
        main_app -->|utilizes| frontend_utils
    end

    subgraph backend ["Backend API<br>Django, Python"]
        django_core["Django Core<br>Python"]
        api_views["API Views<br>Django REST Framework"]
        api_serializers["API Serializers<br>Django REST Framework"]
        db_models["Database Models<br>Django ORM"]
        data_commands["Data Management Commands<br>Django"]
        api_utils["API Utilities<br>Python"]

        django_core -->|defines routes for| api_views
        api_views -->|serializes/deserializes data with| api_serializers
        api_views -->|queries/updates| db_models
        api_views -->|applies logic from| api_utils
        data_commands -->|modifies| db_models
    end

    subgraph db ["Database<br>PostgreSQL"]
        postgres["PostgreSQL Database<br>SQL"]
    end

    user -->|accesses| proxy
    proxy -->|serves| frontend
    proxy -->|proxies API to| backend
    frontend -->|makes API calls to| backend
    backend -->|reads/writes data from| db
    db -->|stores data for| backend
```

---

## ⚙️ Local Development

These steps will help you run the project on your local machine for development and testing.

### 1. Clone the project

```bash
git clone git@github.com:MrFR0D0/foodgram.git
cd foodgram
```

### 2. Create the `.env` file

In the project root, create a `.env` file and fill it in using the template below. For a local run, setting `SECRET_KEY` is enough.

```env
# Django settings
SECRET_KEY='your_secret_key'
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CSRF_TRUSTED_ORIGINS=http://localhost:8000,http://127.0.0.1:8000

# PostgreSQL settings
POSTGRES_DB=foodgram
POSTGRES_USER=foodgram_user
POSTGRES_PASSWORD=foodgram_password
DB_HOST=db
DB_PORT=5432

# Admin password for admin@admin.com (empty: no admin is created)
DJANGO_SUPERUSER_PASSWORD=
```

### 3. Run with Docker Compose

This command builds all the required images and starts the containers for the backend, frontend, database and web server.

```bash
docker-compose -f ./infra/docker-compose.yml -p foodgram up --build
```

Once started, the project is available at [http://localhost:8000/](http://localhost:8000/).

---

## 🚀 Automated Deployment (CI/CD)

The deployment pipeline is automated with **GitHub Actions**. The workflow runs on every push: the code is checked on any branch, while images are built and deployed only from the `main` branch.

### How it works

1.  **Code check:** the code is linted with `ruff`.
2.  **Building and publishing images:** Docker images for the backend, frontend and Nginx gateway are built and pushed to Docker Hub.
3.  **Deployment to the server** *(currently disabled: the production server has been shut down, and a static version is available on GitHub Pages)*:
    -   GitHub Actions connects to the server over SSH.
    -   The `infra/docker-compose.production.yml` file is copied to the server.
    -   A `.env` file is created from a secret stored in GitHub and copied to the server.
    -   `docker compose` stops the old containers, pulls the fresh images from Docker Hub and starts the project.
4.  **Notification:** after a successful deployment, a message is sent to Telegram *(disabled together with the deployment step)*.

### Deployment setup

For automated deployment, configure **Secrets** in your GitHub repository. Go to `Settings` > `Secrets and variables` > `Actions` and add the following secrets:

| Secret | Description | Example |
|---|---|---|
| `DOCKER_USERNAME` | Your Docker Hub username. | `myusername` |
| `DOCKER_PASSWORD` | Docker Hub password or access token. | `dckr_pat_...` |
| `HOST` | IP address or domain of your server. | `123.45.67.89` |
| `USER` | Username for the SSH connection. | `ubuntu` |
| `SSH_KEY` | Private SSH key for access to the server. | `-----BEGIN OPENSSH PRIVATE KEY-----...` |
| `SSH_PASSPHRASE` | (Optional) Passphrase for your SSH key. | `your_passphrase` |
| `DOT_ENV` | **The full contents** of your production `.env` file. | `SECRET_KEY=...` `POSTGRES_PASSWORD=...` |
| `TELEGRAM_TO` | ID of your Telegram chat or user. | `123456789` |
| `TELEGRAM_TOKEN` | Your Telegram bot token. | `123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11` |

Once these secrets are set (and the deployment steps are enabled again), every push to the `main` branch automatically starts the deployment.

---

## 📚 API Documentation

Once the project is running, the API documentation is available at:

- [http://localhost:8000/api/docs/](http://localhost:8000/api/docs/)

---

## 👨‍💻 Author

**Dmitrii Nikolaev**

- GitHub: [@MrFR0D0](https://github.com/MrFR0D0)

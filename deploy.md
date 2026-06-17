# Step-by-Step Deployment Guide: Django & PostgreSQL on Render

This guide provides a clear, step-by-step walkthrough to deploy the **Prediction Hub** Django application and its **PostgreSQL** database to **Render**.

---

## Prerequisites

Ensure you have the following before starting the deployment:
1. A **GitHub** account and your project repository pushed to GitHub.
2. A **Render** account (Sign up at [render.com](https://render.com/)).
3. `requirements.txt` containing all dependencies (including `gunicorn` and `whitenoise`).
4. `settings.py` configured with `WhiteNoiseMiddleware` (already done).

---

## Step 1: Create a PostgreSQL Database on Render

1. Log in to your [Render Dashboard](https://dashboard.render.com/).
2. Click **New** (top-right) and select **PostgreSQL**.
3. Fill in the database details:
   - **Name:** `prediction-hub-db`
   - **Database Name:** `prediction_hub`
   - **User:** `postgres`
   - **Region:** Choose a region close to your users (e.g., `Singapore` or `Oregon`).
   - **Database Password:** *(Leave empty for auto-generation, or type a secure password)*
   - **Datadog API Key:** *(Optional, leave blank)*
   - **Plan:** Select **Free** (or any tier of your choice).
4. Click **Create Database**.
5. Once created, wait for the database status to show as **Available**.
6. Under the **Connections** section, copy the following values (you will need them in Step 3):
   - **Internal Database URL** (e.g., `postgres://postgres:...:5432/prediction_hub`)
   - **Hostname**
   - **Database Name**
   - **Username**
   - **Password**
   - **Port** (usually `5432`)

---

## Step 2: Push Your Code to GitHub

Make sure all recent changes are committed and pushed to GitHub:

```bash
git add .
git commit -m "Configure production settings and deploy guide"
git push origin main
```

---

## Step 3: Create a Web Service on Render

1. From the Render Dashboard, click **New** -> **Web Service**.
2. Select **Build and deploy from a Git repository**.
3. Connect your GitHub repository (`Prediction-hub`).
4. Configure the service settings:
   - **Name:** `prediction-hub-web`
   - **Region:** Choose the same region as your PostgreSQL database.
   - **Branch:** `main` (or whichever branch you push to).
   - **Runtime:** `Python`
   - **Build Command:**
     ```bash
     pip install -r requirements.txt && python manage.py migrate && python create_superuser.py && python manage.py collectstatic --noinput
     ```
   - **Start Command:**
     ```bash
     gunicorn prediction_hub.wsgi:application
     ```
   - **Plan:** Select **Free** (or appropriate plan).

---

## Step 4: Configure Environment Variables on Render

In the Web Service configuration dashboard, navigate to the **Environment** tab, click **Add Environment Variable**, and enter the following key-value pairs:

| Key | Value | Notes |
| :--- | :--- | :--- |
| `SECRET_KEY` | *[Paste a secure random string]* | e.g. generate one using a secret key generator |
| `DEBUG` | `False` | Run Django in production mode |
| `DB_NAME` | `prediction_hub` | Name of database |
| `DB_USER` | `postgres` | Database user |
| `DB_PASSWORD` | *[Paste PostgreSQL password]* | From Step 1 |
| `DB_HOST` | *[Paste PostgreSQL Hostname]* | From Step 1 |
| `DB_PORT` | `5432` | Default PostgreSQL port |
| `DJANGO_SUPERUSER_USERNAME` | `admin` | Your desired admin username |
| `DJANGO_SUPERUSER_EMAIL` | `admin@example.com` | Your admin email |
| `DJANGO_SUPERUSER_PASSWORD` | *[Choose a secure password]* | Your admin password (required to create superuser) |

---

## Step 5: Automatic Database Migrations & Superuser Creation

On Render's Free Tier, the interactive terminal/shell is disabled. Therefore, we automate database migrations and admin user creation directly in the **Build Command** (as configured in Step 3).

Every time you deploy your project:
1. Render runs the build script.
2. `python manage.py migrate` is executed, updating the database schema automatically.
3. `python create_superuser.py` is executed, which safely creates your Django superuser using the `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, and `DJANGO_SUPERUSER_PASSWORD` environment variables you set in Step 4. If the user already exists, it skips creation without failing the build.
4. `python manage.py collectstatic --noinput` is executed, collecting static files.

---

## Step 6: Verify Your Deployment

1. Once deployment succeeds, click on the **Live URL** provided at the top of your Render Web Service page (looks like `https://prediction-hub-web.onrender.com`).
2. Verify that:
   - The landing page loads correctly.
   - Static files (stylesheets, JavaScript, icons) render properly.
   - You can sign in / sign up (verifies database connection).
   - You can run predictions (verifies ML models are loaded correctly).

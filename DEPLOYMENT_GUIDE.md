# Deployment Guide: Prediction Hub

A comprehensive, beginner-friendly guide for deploying the **Prediction Hub** Django application and its **PostgreSQL** database from local development to production.

---

## 1. Project Overview

### 1.1 Technology Stack
The Prediction Hub application uses a modern, robust, and data-driven web stack:
* **Backend Framework:** Django (Python 3.11+)
* **Database Management System:** PostgreSQL (Production), SQLite (Local Fallback)
* **Frontend Layer:** HTML5, CSS3, JavaScript (Vanilla), Bootstrap 5, Bootstrap Icons
* **Machine Learning Engine:** Scikit-learn (utilizing trained `.pkl` model pipelines), Pandas, NumPy, XGBoost, Joblib
* **PDF Report Generator:** ReportLab

### 1.2 System Architecture
The application runs as a monolithic Django service, communicating synchronously with a PostgreSQL database. The machine learning models are loaded dynamically into memory on-demand from local `.pkl` files stored on disk.

```mermaid
graph TD
    User([User Browser]) -->|HTTPS Requests| WebApp[Django Application]
    WebApp -->|ORM Queries| DB[(PostgreSQL Database)]
    WebApp -->|Loads Serialized Pipelines| ML[ml_models/*.pkl]
    WebApp -->|Generates PDFs| PDF[ReportLab Engine]
    WebApp -->|Serves Static Files| Static[Static Directory / CDN]
```

### 1.3 Production Deployment Architecture
For production, the static assets should ideally be compiled and served efficiently, while the Django server is managed by an WSGI runner (like Gunicorn) behind a reverse proxy. The PostgreSQL database runs as a managed service on the cloud host (Render or Railway).

```mermaid
graph LR
    Client([Client Browser]) -->|HTTPS| Proxy[Cloud Load Balancer / CDN]
    Proxy -->|Static/Media Requests| CloudStorage[Served Assets]
    Proxy -->|Dynamic Requests| Gunicorn[Gunicorn WSGI Server]
    Gunicorn -->|Django WSGI App| Django[Django Core]
    Django -->|Database Connection| ManagedDB[(Managed PostgreSQL Instance)]
    Django -->|Memory cache| Models[Trained ML Model Files]
```

---

## 2. Pre-Deployment Checklist

Before deploying, ensure you have the correct versions and files verified locally:

- [ ] **Python Version:** Python `3.11.x` (recommended) or higher.
- [ ] **Django Version:** Django `5.0` or higher.
- [ ] **PostgreSQL Version:** PostgreSQL `15` or higher.
- [ ] **Virtual Environment:** Active and clean local `.venv` environment.
- [ ] **Dependencies File:** Up-to-date `requirements.txt` containing all required libraries.
- [ ] **Environment File:** Proper `.env` configured for local testing and production variable design ready.
- [ ] **Static Assets:** CSS, JS, and image directories structured and ready for `collectstatic`.
- [ ] **Media Files:** Folders created for user uploads and generated PDF report storage.
- [ ] **ML Models:** Verify the following model files are present inside the `ml_models/` folder:
  - `loan_model.pkl`
  - `credit_card_model.pkl`
  - `diabetes_model.pkl`
  - `heart_model.pkl`
  - `placement_model.pkl`
  - `career_model.pkl`
  - `career_label_encoder.pkl`

---

## 3. Local PostgreSQL Setup

Follow these steps to configure PostgreSQL database locally before pushing to production:

### 3.1 Installation
1. **Download PostgreSQL:** Head to [PostgreSQL Official Download Page](https://www.postgresql.org/download/) and download the interactive installer for your OS (Windows/macOS/Linux).
2. **Install pgAdmin:** Ensure the **pgAdmin 4** checkbox is ticked during the PostgreSQL installation process. This is the official graphical administration tool.
3. **Superuser Credentials:** During installation, configure a password for the default `postgres` superuser. Keep the default port as `5432`.

### 3.2 SQL Commands for Database Creation
Open your terminal, launch the PostgreSQL command-line interface (`psql`), and run the following commands to set up the database and a dedicated user:

```sql
-- 1. Create a dedicated user for the Django application
CREATE USER db_user WITH PASSWORD 'secure_password_here';

-- 2. Create the production database
CREATE DATABASE prediction_hub OWNER db_user;

-- 3. Grant privileges to the new user on the database
GRANT ALL PRIVILEGES ON DATABASE prediction_hub TO db_user;

-- 4. Set standard encoding and isolation levels recommended for Django
ALTER ROLE db_user SET client_encoding TO 'utf8';
ALTER ROLE db_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE db_user SET timezone TO 'UTC';
```

---

## 4. Django PostgreSQL Configuration

Django connects to PostgreSQL using the `psycopg2-binary` library. 

### 4.1 Required Libraries
Ensure the binary package is installed and added to your environment:
```bash
pip install psycopg2-binary
```

### 4.2 Django Settings Configuration
Modify the database settings in your [settings.py](file:///c:/Users/HP/OneDrive/Desktop/Prediction%20Hub/prediction_hub/settings.py) to read database credentials from environment variables using `decouple`.

```python
# settings.py
from decouple import config

# Database
# Uses PostgreSQL if DB_NAME is set in the environment, otherwise falls back to local SQLite
if config('DB_NAME', default=''):
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': config('DB_NAME'),
            'USER': config('DB_USER'),
            'PASSWORD': config('DB_PASSWORD'),
            'HOST': config('DB_HOST', default='localhost'),
            'PORT': config('DB_PORT', default='5432'),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }
```

---

## 5. Environment Variables (.env)

Production security dictates that secret data should never be hardcoded into the codebase. Use a `.env` file locally, and deploy variables using the hosting provider's dashboard.

### 5.1 Complete `.env` Template
Create a file named `.env` in the root folder (same directory as `manage.py`):

```env
# SECURITY WARNING: Keep the secret key used in production secret!
SECRET_KEY=django-insecure-your-super-long-random-production-key-here

# SECURITY WARNING: Don't run with debug turned on in production!
DEBUG=False

# Comma-separated list of hosts/domain names that this Django site can serve
ALLOWED_HOSTS=localhost,127.0.0.1,your-production-app.onrender.com

# --- PostgreSQL Database Credentials ---
DB_ENGINE=postgres
DB_NAME=prediction_hub
DB_USER=postgres
DB_PASSWORD=your_postgresql_password
DB_HOST=localhost
DB_PORT=5432

# (Optional) Full connection string used by some platforms
DATABASE_URL=postgres://postgres:your_postgresql_password@localhost:5432/prediction_hub

# --- Email Configuration ---
EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-specific-email-password
DEFAULT_FROM_EMAIL=Prediction Hub <noreply@predictionhub.com>
```

> [!CAUTION]
> Never commit your `.env` file to your Git repository! Ensure `.env` is listed in your `.gitignore` file before pushing code.

---

## 6. Requirements.txt Generation

To deploy your application, you must capture the list of Python packages installed in your environment.

### 6.1 Generate dependencies
Run the following command within your active virtual environment:
```bash
pip freeze > requirements.txt
```

### 6.2 Verification
Verify that `requirements.txt` contains critical production dependencies:
* `Django>=5.0`
* `psycopg2-binary`
* `python-decouple`
* `gunicorn` (needed as the production web server)
* `scikit-learn`
* `pandas`
* `numpy`
* `joblib`
* `xgboost`

---

## 7. Production Settings

Open [settings.py](file:///c:/Users/HP/OneDrive/Desktop/Prediction%20Hub/prediction_hub/settings.py) and apply the following modifications for a secure production run:

```python
# settings.py
from decouple import config

# Disable debug output in production
DEBUG = config('DEBUG', default=False, cast=bool)

# Define allowed host domains
ALLOWED_HOSTS = [h.strip() for h in config('ALLOWED_HOSTS', default='127.0.0.1').split(',') if h.strip()]

# SECURITY: Set secure cookie parameters if HTTPS is active
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    SECURE_BROWSER_XSS_FILTER = True
    SECURE_CONTENT_TYPE_NOSNIFF = True
    SECURE_HSTS_SECONDS = 31536000  # 1 year
    SECURE_HSTS_INCLUDE_SUBDOMAINS = True
    SECURE_HSTS_PRELOAD = True

# CSRF Trusted Origins (needed for Django 4.0+)
CSRF_TRUSTED_ORIGINS = [
    'https://your-production-app.onrender.com',
    'https://yourdomain.com',
]
```

---

## 8. Static Files Configuration

Django does not serve static files (CSS, JS, images) in production when `DEBUG = False`.

### 8.1 Setup settings.py
Configure the static folders in [settings.py](file:///c:/Users/HP/OneDrive/Desktop/Prediction%20Hub/prediction_hub/settings.py):

```python
# settings.py
STATIC_URL = '/static/'
STATICFILES_DIRS = [BASE_DIR / 'static']

# The absolute path to the directory where collectstatic will collect static files for deployment.
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

### 8.2 Build Command
During deployment, run the following command to collect all static files into `staticfiles/`:
```bash
python manage.py collectstatic --noinput
```

---

## 9. Media Files Configuration

Media files are user-uploaded files or generated documents (like prediction history PDF reports).

### 9.1 Configure settings.py
```python
# settings.py
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

---

## 10. ML Model Deployment

Machine learning model files (`.pkl`) represent the core forecasting logic of the application. They must be packaged, verified, and loaded correctly.

### 10.1 Folder Structure
Store the model files in a dedicated `ml_models/` directory at the project root level:

```text
prediction_hub/
├── ml_models/
│   ├── loan_model.pkl
│   ├── credit_card_model.pkl
│   ├── diabetes_model.pkl
│   ├── heart_model.pkl
│   ├── placement_model.pkl
│   ├── career_model.pkl
│   └── career_label_encoder.pkl
```

### 10.2 Model Loading Utilities
To load models safely in production views, use a centralized path utility:

```python
# Inside your ML application utility files (e.g. finance/utils.py, health/utils.py)
import joblib
from django.conf import settings

def load_ml_model(model_name):
    """Loads a serialized Scikit-learn model pipeline from the ml_models directory."""
    model_path = settings.ML_MODELS_DIR / model_name
    try:
        return joblib.load(model_path)
    except FileNotFoundError:
        raise FileNotFoundError(f"Model file {model_name} could not be found at {model_path}.")
    except Exception as e:
        raise RuntimeError(f"Error loading model {model_name}: {str(e)}")
```

---

## 11. GitHub Setup

Ensure your project is tracked by Git and pushed to a remote GitHub repository.

```bash
# 1. Initialize git
git init

# 2. Add files (make sure .env and venv are in .gitignore!)
git add .

# 3. Create initial commit
git commit -m "Configure production setup and styling fixes"

# 4. Link to GitHub repository
git branch -M main
git remote add origin https://github.com/yourusername/prediction-hub.git

# 5. Push code to main branch
git push -u origin main
```

---

## 12. Render Deployment (Primary Method)

Render is an excellent platform for deploying web applications and hosting databases.

### 12.1 Step 1: Create a PostgreSQL database instance on Render
1. Log in to [Render Dashboard](https://dashboard.render.com/).
2. Click **New** -> **PostgreSQL**.
3. Fill in the Database details:
   * **Name:** `prediction-hub-db`
   * **Database Name:** `prediction_hub`
   * **User:** `postgres`
   * **Region:** Choose the region closest to your target audience.
   * **Plan:** Free or Hobby.
4. Click **Create Database**.
5. Once active, copy the **Internal Database URL** (for Render services) and **External Database URL** (for local migrations/backups).

### 12.2 Step 2: Create a Web Service on Render
1. Click **New** -> **Web Service**.
2. Connect your GitHub repository containing the Prediction Hub code.
3. Configure the service parameters:
   * **Name:** `prediction-hub-web`
   * **Runtime:** `Python`
   * **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   * **Start Command:** `gunicorn prediction_hub.wsgi:application`
   * **Instance Type:** Free or Starter.

### 12.3 Step 3: Configure Environment Variables
In the Render Web Service dashboard, navigate to the **Environment** tab and add:

| Key | Value |
| :--- | :--- |
| `SECRET_KEY` | *(A secure random string)* |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `prediction-hub-web.onrender.com` |
| `DATABASE_URL` | *(Paste the Internal Database URL from Step 1)* |
| `DB_NAME` | `prediction_hub` |
| `DB_USER` | `postgres` |
| `DB_PASSWORD` | *(Paste database password)* |
| `DB_HOST` | *(Paste database host URL)* |
| `DB_PORT` | `5432` |

### 12.4 Step 4: Run Migrations on Render
In the Render Dashboard, open the **Shell** tab of your Web Service and run:
```bash
python manage.py migrate
```

---

## 13. Railway Deployment (Alternative Method)

Railway offers a highly responsive, developer-friendly cloud environment.

### 13.1 Step 1: Add PostgreSQL database
1. Click **New Project** -> **Provision PostgreSQL**.
2. Railway will automatically create a database container and provision credentials.

### 13.2 Step 2: Deploy Django Web Service
1. Click **New** -> **GitHub Repo** and connect your Prediction Hub code.
2. In the variables section, Railway will automatically link the database if you use:
   `DATABASE_URL=${{Postgres.DATABASE_URL}}`
3. Add other environment variables manually (`SECRET_KEY`, `DEBUG=False`, `ALLOWED_HOSTS`).
4. Set the build command:
   ```bash
   pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput
   ```
5. Railway will automatically detect the entry point or run `gunicorn prediction_hub.wsgi:application`.

---

## 14. Custom Domain Setup

To link a custom domain (e.g. `yourdomain.com`) to your Render web application:

1. **Purchase Domain:** Purchase a domain name from a registrar (e.g. Namecheap, GoDaddy).
2. **Add Domain in Render:** Go to your Render Web Service -> **Settings** -> **Custom Domains** -> **Add Custom Domain**.
3. **Configure DNS Records:**
   Log in to your domain registrar and create these DNS records:
   
   | Record Type | Host / Name | Target / Value |
   | :--- | :--- | :--- |
   | `CNAME` | `www` | `prediction-hub-web.onrender.com` |
   | `A` | `@` | *(Render's IP Address provided in Settings)* |

4. **SSL Setup:** Render automatically provisions free, auto-renewing Let's Encrypt SSL certificates for your custom domain once DNS propagation completes.

---

## 15. PostgreSQL Production Backup

Perform regular backups to safeguard against accidental data corruption or loss.

### 15.1 Export Database (Backup)
Run this command from your local machine to backup the production database remotely:
```bash
pg_dump -H your-external-db-host.render.com -U postgres -d prediction_hub -f backup.sql
```

### 15.2 Import Database (Restore)
To restore database states from a local SQL file:
```bash
psql -H your-external-db-host.render.com -U postgres -d prediction_hub -f backup.sql
```

---

## 16. Common Deployment Errors & Troubleshooting

### 16.1 Static Files Not Loading (404 Stylesheet Error)
* **Cause:** `collectstatic` was not run during building, or Gunicorn doesn't serve static files.
* **Solution:** Ensure `python manage.py collectstatic --noinput` is in the build script. Alternatively, install `whitenoise` middleware to let Django serve static assets securely:
  ```bash
  pip install whitenoise
  ```
  Add it to your `MIDDLEWARE` block in `settings.py` right below `SecurityMiddleware`:
  ```python
  MIDDLEWARE = [
      'django.middleware.security.SecurityMiddleware',
      'whitenoise.middleware.WhiteNoiseMiddleware',
      ...
  ]
  ```

### 16.2 Database Connection Timeout Error
* **Cause:** Wrong credentials or connection string, or host port is blocked.
* **Solution:** Verify that the environment variable values (`DB_HOST`, `DB_PASSWORD`) match the internal/external database credentials exactly.

### 16.3 ModuleNotFoundError
* **Cause:** A package (e.g. `psycopg2-binary`, `xgboost`) is installed locally but not listed in `requirements.txt`.
* **Solution:** Regenerate your `requirements.txt` using `pip freeze > requirements.txt` and redeploy.

### 16.4 Migration Issues (Relation "x" does not exist)
* **Cause:** Changes to database models were made, but migrations were not run on the server.
* **Solution:** Open the Render/Railway Web Service shell and run:
  ```bash
  python manage.py migrate
  ```

### 16.5 500 Internal Server Error
* **Cause:** Generic server crash (could be model path missing or missing key).
* **Solution:** Set `DEBUG=True` temporarily in Render variables to view the detailed traceback, resolve the issue, and set `DEBUG=False` back immediately.

---

## 17. Deployment Verification Checklist

Once deployed, visit your live URL and verify the following functions:

- [ ] **Accessibility:** Home page and login page load securely over HTTPS.
- [ ] **Authentication:** Register a new user, log out, log in again.
- [ ] **Sidebar Layout:** Ensure the bottom fixed profile section is visible on mobile and menu scrolling operates independently.
- [ ] **Database Integrity:** View "Prediction History" page to verify PostgreSQL database selects work.
- [ ] **Prediction Models:** Submit a sample request (e.g. Loan prediction, Health check). Confirm ML models load and return accurate outcomes.
- [ ] **Report System:** Generate a PDF report from a history details view and download it.
- [ ] **Interactive Dashboard:** Verify that counters and charts render user statistics dynamically.

---

## 18. Recommended Production Structure

Ensure your production folder structure matches this standard:

```text
prediction_hub/
├── .env                  # Excluded from git (added in Render/Railway dashboard)
├── .gitignore            # Specifying .env, venv/, and staticfiles/
├── manage.py
├── requirements.txt      # Production python dependencies list
├── prediction_hub/
│   ├── __init__.py
│   ├── settings.py       # Decoupled keys and production security flags
│   ├── urls.py
│   └── wsgi.py           # Production Gunicorn hooks
├── accounts/             # Login, profile, and password update views
├── finance/              # Loan & credit predictions
├── health/               # Diabetes & heart predictions
├── education/            # Career & placement predictions
├── history/              # History model logging & PDF generator services
├── ml_models/            # Directory containing trained .pkl model files
├── static/               # Core design system stylesheet & main.js
└── templates/            # Layout base templates and UI blocks
```

---

## 19. Cost Analysis

### 19.1 Free Tier Deployment
* **Render:** 
  * Web Service (Free tier): 512MB RAM (sleeps after 15 minutes of inactivity).
  * PostgreSQL (Free tier): 1GB Storage, expires after 90 days.
* **Railway:** 
  * Free trial offers $5.00 credit or 500 hours execution time.

### 19.2 Recommended Paid Production Tier
For a production environment requiring high uptime and persistence:

| Resource | Service | Specifications | Expected Monthly Cost |
| :--- | :--- | :--- | :--- |
| **Django Web App** | Render Web Service (Starter) | 512MB RAM, Dedicated CPU | ~$7.00 / month |
| **Database** | Render PostgreSQL (Hobby) | 1GB Storage, Unlimited life | ~$7.00 / month |
| **Total Cost** | | | **~$14.00 / month** |

---

## 20. Final Deployment Workflow

Follow this step-by-step roadmap to go live:

```text
[Local Development] 
       │ 
       ▼ (Verify models locally, save settings, commit changes)
   [GitHub] 
       │ 
       ▼ (Push commits to main branch)
[PostgreSQL Database] 
       │ 
       ▼ (Provision cloud database, copy Internal URL)
 [Render / Railway] 
       │ 
       ▼ (Connect GitHub repo, load env variables, execute migrations)
[Live Production Site]
```

1. Commit all layout, terminology, and database settings locally.
2. Push your changes to your remote GitHub repository (`git push origin main`).
3. Deploy your PostgreSQL instance on Render/Railway.
4. Deploy your Django Web Service, feeding it database credentials via Environment Variables.
5. Visit your production domain, register, and verify functionality using the **Deployment Verification Checklist**.

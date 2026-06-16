# Prediction Hub

AI Prediction Hub is a multi-domain machine learning platform that provides intelligent predictions across Finance, Healthcare, and Education domains. Users can register, log in, submit prediction requests, view results, track prediction history, and access analytics dashboards.

## Technologies Used
- **Backend:** Django, Python
- **Machine Learning:** Scikit-learn, Pandas, NumPy, XGBoost, Joblib
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap 5
- **Database:** PostgreSQL (Production ready), SQLite (Development)

---

## Setup Instructions

### 1. Prerequisites
- Python 3.8+
- PostgreSQL (for database)

---

### 2. PostgreSQL Database Setup (Windows)

Follow these steps to install and configure PostgreSQL for the Prediction Hub project:

#### Step 2.1: Install PostgreSQL
1. Download the PostgreSQL installer for Windows from the official website: [https://www.postgresql.org/download/windows/](https://www.postgresql.org/download/windows/)
2. Run the installer.
3. During installation, it will ask for a **password** for the default `postgres` superuser. **Remember this password** as you will need it for the `.env` file later.
4. Keep the default port as `5432` and the default locale settings.
5. Finish the installation. You can uncheck "Stack Builder" at the end if you don't need additional tools.

#### Step 2.2: Create the Database using pgAdmin
1. Open the **pgAdmin 4** application from your Start Menu (it was installed along with PostgreSQL).
2. It will ask for a master password the first time. Set one up.
3. In the left panel, expand the **Servers** node and double-click your PostgreSQL server to connect. It will ask for the password you set in Step 2.1.
4. Right-click on **Databases** -> **Create** -> **Database...**
5. In the "Database" field, enter exactly: `prediction_hub`
6. Click **Save**.

*(Alternatively, if you prefer the command line, you can open `SQL Shell (psql)`, log in, and run: `CREATE DATABASE prediction_hub;`)*

---

### 3. Project Environment Setup

1. **Open a terminal** (Command Prompt or PowerShell) and navigate to the project folder.
   ```bash
   cd "C:\path\to\Prediction Hub"
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   ```bash
   venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

### 4. Configure Environment Variables

1. Open the `.env` file located in the root directory (same folder as `manage.py`).
2. Update the `.env` file to use PostgreSQL by uncommenting the PostgreSQL block and adding your password. It should look like this:

```env
SECRET_KEY=your-super-secret-key-change-this-in-production
DEBUG=True

# --- DATABASE CONFIGURATION ---
# Default is SQLite. To use PostgreSQL, comment out DB_ENGINE=sqlite3
# and uncomment the PostgreSQL variables below.

# DB_ENGINE=sqlite3

# PostgreSQL Configuration
DB_ENGINE=postgres
DB_NAME=prediction_hub
DB_USER=postgres
DB_PASSWORD=your_postgres_password_here  # <--- Change this to your actual password
DB_HOST=localhost
DB_PORT=5432
```

---

### 5. Train Machine Learning Models

Before the application can make predictions, you must train the local models:
```bash
python ml_models/train_models.py
```
This will train 6 models and save `.pkl` files in the `ml_models` directory.

---

### 6. Apply Migrations to PostgreSQL

Now that Django is connected to your new PostgreSQL database, you need to create all the database tables:
```bash
python manage.py makemigrations
python manage.py migrate
```

*(Optional)* Create an admin superuser to manage the site:
```bash
python manage.py createsuperuser
```

---

### 7. Run the Development Server

Start the Django development server:
```bash
python manage.py runserver
```

Open your web browser and navigate to: **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)**

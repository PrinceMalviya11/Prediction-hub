import os
import django

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'prediction_hub.settings')
django.setup()

from django.contrib.auth import get_user_model

def create_admin():
    User = get_user_model()
    
    # Retrieve credentials from environment variables, fallback to defaults
    username = os.environ.get('DJANGO_SUPERUSER_USERNAME', 'Prince01')
    email = os.environ.get('DJANGO_SUPERUSER_EMAIL', 'princemalaviya11@gmail.com')
    password = os.environ.get('DJANGO_SUPERUSER_PASSWORD','prince@11')
    
    if not password:
        print("DJANGO_SUPERUSER_PASSWORD environment variable not set. Skipping superuser creation.")
        return

    if not User.objects.filter(username=username).exists():
        print(f"Creating superuser '{username}'...")
        User.objects.create_superuser(username=username, email=email, password=password)
        print("Superuser created successfully.")
    else:
        print(f"Superuser '{username}' already exists. Skipping.")

if __name__ == '__main__':
    create_admin()

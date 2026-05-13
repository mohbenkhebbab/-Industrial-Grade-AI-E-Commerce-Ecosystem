from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model
from .models import DimUser

User = get_user_model()

class DimUserBackend(ModelBackend):
    def authenticate(self, request, username=None, password=None, **kwargs):
        try:
            # 1. Check if user exists in 'dim_user' using mail and motdepasse
            dim_user = DimUser.objects.using('default').get(mail=username, motdepasse=password)
            
            # 2. Get or create the corresponding Django User
            user, created = User.objects.get_or_create(email=dim_user.mail, defaults={
                'username': dim_user.mail,
                'first_name': dim_user.prenom,
                'last_name': dim_user.nom,
                'role': 'CMO' # Default role
            })
            
            # 3. Update role and superuser status based on dim_user
            role_map = {'Marketing': 'CMO', 'Finance': 'CFO', 'Tech': 'CIO', 'Admin': 'CIO'}
            user.role = role_map.get(dim_user.role, 'CMO')
            
            if dim_user.role == 'Admin':
                user.is_superuser = True
                user.is_staff = True
            
            user.save()
            
            return user
        except DimUser.DoesNotExist:
            return None
        except Exception as e:
            print(f"Auth Error: {e}")
            return None

# Структура управления ограничениями доступа

## Уровни доступа

### 1. Анонимные пользователи
-  **Доступ:** `/login/`, `/register/`
-  **Ограничения:** Все защищенные эндпоинты

### 2. Аутентифицированные пользователи
-  **Доступ:** Личный кабинет, свой профиль, список пользователей
-  **Ограничения:** Чужие профили, чувствительный контент

### 3. Персонал (`is_staff = True`)
-  **Доступ:** Все действия + администрирование профилей
-  **Ограничения:** Нет

### 4. Пользователи с `can_view_sensitive`
-  **Доступ:** Чувствительный контент (`/test-forbidden/`)
-  **Ограничения:** Зависит от других прав

---

## Механизмы контроля

### Миксины
- `LoginRequiredMixin` — стандартная аутентификация  
- `LoginRequired401Mixin` — возвращает 401 вместо редиректа  
- `UserPassesTestMixin` — кастомные проверки через `test_func()`

### Проверки в коде
```python
# Ролевой доступ
request.user.is_staff
request.user == profile.user

# Разрешения
user.has_perm('myauth.can_view_sensitive')

# Кастомные проверки
def test_func(self):
    return self.request.user.is_staff or self.request.user == profile.user
```
### Model
```python
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=150, null=False)
    last_name = models.CharField(max_length=150, null=False)
    middle_name = models.CharField(max_length=150, blank=True)
    avatar = models.ImageField(null=True, blank=True, upload_to=profile_avatar_directory_path)

    class Meta:
        permissions = [
            ("can_view_sensitive", "Can view sensitive content"),
        ]
```
### Custom authenticate
```python
class EmailBackend:
    def authenticate(self, request, email=None, password=None, **kwargs):
        if email is None or password is None:
            return None

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return None

        if user.check_password(password) and user.is_active:
            return user

        return None

    def get_user(self, user_id):
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
```

### Матрица доступа

| Эндпоинт               | Аноним | Пользователь         | Staff |
|------------------------|--------|----------------------|-------|
| `/login/`, `/register/` | ✅     | ✅                    | ✅    |
| `/about-me/`, `/users/` | ❌     | ✅                    | ✅    |
| `/users/<pk>/edit/`     | ❌     | Только свой          | ✅    |
| `/test-forbidden/`      | ❌     | Только с разрешением | ✅ |

### Обработка ошибок

- 401 — через LoginRequired401Mixin (шаблон 401.html)
- 403 — через PermissionDenied или handle_no_permission() (шаблон 403.html)

### Безопасность

- CSRF защита во всех формах
- Проверка пароля при изменении учетных данных
- Валидация уникальности email
- Множественные проверки прав в каждом представлении
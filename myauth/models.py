from django.contrib.auth.models import User
from django.db import models


# Create your models here.

def profile_avatar_directory_path(instance: "Profile", filename: str) -> str:
    return "profile/profile_{pk}/preview/{filename}".format(
        pk=instance.pk,
        filename=filename,
    )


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
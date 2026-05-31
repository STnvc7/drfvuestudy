from django.db import models
from django.utils import timezone

class BaseModel(models.Model):
    created_at = models.DateTimeField(db_index=True, default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class BaseReadOnlyModel(models.Model):
    """
    既存DBからの読み取り専用モデルの基底クラス。
    - `managed = False` によりマイグレーション対象外
    - `save()` / `delete()` を無効化
    """
    class Meta:
        abstract = True
        managed = False
    def save(self, *args, **kwargs):
        raise NotImplementedError(
            f"{self.__class__.__name__} is a read-only model. save() is disabled."
        )
    def delete(self, *args, **kwargs):
        raise NotImplementedError(
            f"{self.__class__.__name__} is a read-only model. delete() is disabled."
        )
        
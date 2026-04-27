from django.db import models


# Create your models here.
class Question(models.Model):
    question_test = models.CharField(max_length=200)  # 问题文本
    pub_date = models.DateTimeField("date published")  # 发布时间

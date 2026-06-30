from django.db import models
from datetime import datetime as dt


class Room(models.Model):
    name = models.CharField(max_length=1000)

    def __str__(self):
        return f"{self.id}, {self.name}"


class Message(models.Model):
    value = models.CharField(max_length=1_000_000)
    date = models.DateTimeField(default=dt.now, blank=True)
    user_name = models.CharField(max_length=30)
    room = models.ForeignKey(Room, on_delete=models.CASCADE)
    
    def __str__(self):
        return f"{self.id}, {self.user_name}, {self.value} ({self.date})"

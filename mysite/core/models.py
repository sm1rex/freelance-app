from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    ROLE_CHOICES = (
        ('client', 'Client'),
        ('freelancer', 'Freelancer')
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='freelancer')
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return f"{self.username} ({self.role})"
    
class Job(models.Model):
    STATUS_CHOICES = (
        ('open', 'Open'),
        ('claimed', 'Claimed'),
        ('paid', 'Paid'),
        ('delivered', 'Delivered'),
        ('completed', 'Completed')
    )

    title = models.CharField(max_length=255)
    description = models.TextField()
    budget = models.DecimalField(max_digits=8, decimal_places=2)
    deadline = models.DateField()
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='posted_jobs')
    freelancer = models.ForeignKey(User, on_delete=models.SET_NULL, related_name='claimed_jobs', null=True, blank=True)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='open')
    paid = models.BooleanField(default=False)
    recieved = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    archived = models.BooleanField(default=False)


class Message(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_message')
    reciever = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recieved_message')
    content = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def str(self):
        return f"From {self.sender} To {self.reciever} content {self.content} timestamp {self.timestamp}"
    

class Review(models.Model):
    job = models.OneToOneField(Job, on_delete=models.CASCADE)
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews')
    received = models.ForeignKey(User, on_delete=models.CASCADE, related_name='recieved_reviews')
    comment = models.TextField(blank=True)
    rating = models.PositiveIntegerField()

    def str(self):
        return f"{self.reviewer} > {self.received} : {self.rating} / 5"
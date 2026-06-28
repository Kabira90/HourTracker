from django.conf import settings
from django.db import models
from django.utils import timezone

USER_MODEL = settings.AUTH_USER_MODEL

MISS_REASONS = [
    ('sick', 'I was sick'),
    ('family', 'Family responsibilities'),
    ('office', 'Office work'),
    ('travel', 'Travel'),
    ('burnout', 'Burnout'),
    ('laziness', 'Laziness'),
    ('lost_focus', 'Lost focus'),
    ('emergency', 'Emergency'),
    ('other', 'Other'),
]


class DailyLog(models.Model):
    user = models.ForeignKey(USER_MODEL, on_delete=models.CASCADE, related_name='daily_logs')
    date = models.DateField(default=timezone.now)
    deep_work_hours = models.DecimalField(max_digits=4, decimal_places=1)
    satisfaction_percentage = models.PositiveSmallIntegerField()
    missed_reason = models.CharField(max_length=32, choices=MISS_REASONS, blank=True)
    missed_custom_reason = models.CharField(max_length=255, blank=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date']
        unique_together = ('user', 'date')

    def __str__(self):
        return f'{self.user.username} - {self.date} : {self.deep_work_hours}h'

    @property
    def missed_reason_label(self):
        if self.missed_reason == 'other':
            return self.missed_custom_reason or 'Other'
        return dict(MISS_REASONS).get(self.missed_reason, '')


class WeeklySummary(models.Model):
    user = models.ForeignKey(USER_MODEL, on_delete=models.CASCADE, related_name='weekly_summaries')
    week_start = models.DateField()
    total_hours = models.DecimalField(max_digits=5, decimal_places=1)
    average_satisfaction = models.DecimalField(max_digits=5, decimal_places=1)
    consistency_score = models.PositiveSmallIntegerField()
    productivity_grade = models.CharField(max_length=2)
    ai_reflection = models.TextField(blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('user', 'week_start')
        ordering = ['-week_start']

    def __str__(self):
        return f'{self.user.username} - Week of {self.week_start}'

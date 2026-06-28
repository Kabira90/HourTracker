from datetime import timedelta
from django.db.models import Avg, Count, Max, Min, Sum
from django.utils import timezone
from .models import DailyLog, WeeklySummary, MISS_REASONS


WEEKDAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def week_start_for_date(date):
    return date - timedelta(days=date.weekday())


def get_weekly_logs(user, week_start=None):
    if week_start is None:
        today = timezone.localdate()
        week_start = week_start_for_date(today)
    week_end = week_start + timedelta(days=6)
    return DailyLog.objects.filter(user=user, date__range=[week_start, week_end]).order_by('date')


def build_week_summary(user, week_start=None):
    today = timezone.localdate()
    week_start = week_start or week_start_for_date(today)
    logs = list(get_weekly_logs(user, week_start))
    summary = {
        'week_start': week_start,
        'logs': logs,
        'daily_hours': [float(log.deep_work_hours) for log in logs],
        'daily_satisfaction': [log.satisfaction_percentage for log in logs],
        'daily_labels': [log.date.strftime('%a') for log in logs],
        'total_hours': float(sum(log.deep_work_hours for log in logs)),
        'average_hours': float(sum(log.deep_work_hours for log in logs) / len(logs)) if logs else 0.0,
        'average_satisfaction': float(sum(log.satisfaction_percentage for log in logs) / len(logs)) if logs else 0.0,
        'highest_day': max(logs, key=lambda item: item.deep_work_hours) if logs else None,
        'lowest_day': min(logs, key=lambda item: item.deep_work_hours) if logs else None,
        'best_satisfaction_day': max(logs, key=lambda item: item.satisfaction_percentage) if logs else None,
        'lowest_satisfaction_day': min(logs, key=lambda item: item.satisfaction_percentage) if logs else None,
        'missed_days': [log for log in logs if log.deep_work_hours == 0],
        'consistency_score': calculate_consistency(logs),
        'productivity_grade': calculate_productivity_grade(logs),
    }
    summary['weekly_ai_reflection'] = generate_weekly_reflection(summary)
    summary['daily_insights'] = [generate_daily_insight(log) for log in logs]
    summary_record, _ = WeeklySummary.objects.update_or_create(
        user=user,
        week_start=week_start,
        defaults={
            'total_hours': round(summary['total_hours'], 1),
            'average_satisfaction': round(summary['average_satisfaction'], 1),
            'consistency_score': summary['consistency_score'],
            'productivity_grade': summary['productivity_grade'],
            'ai_reflection': summary['weekly_ai_reflection'],
        }
    )
    summary['weekly_summary'] = summary_record
    return summary


def calculate_consistency(logs):
    if not logs:
        return 0
    days_with_hours = sum(1 for log in logs if log.deep_work_hours > 0)
    return int((days_with_hours / 7) * 100)


def calculate_productivity_grade(logs):
    if not logs:
        return 'D'
    total_hours = sum(log.deep_work_hours for log in logs)
    average_satisfaction = sum(log.satisfaction_percentage for log in logs) / len(logs)
    if total_hours >= 35 and average_satisfaction >= 85:
        return 'A+'
    if total_hours >= 28 and average_satisfaction >= 75:
        return 'A'
    if total_hours >= 21 and average_satisfaction >= 65:
        return 'B'
    if total_hours >= 14 and average_satisfaction >= 55:
        return 'C'
    return 'D'


def generate_daily_insight(log):
    if log.deep_work_hours == 0:
        reason = log.missed_reason_label or 'no reason provided'
        return f'Today was missed: {reason}. Reflect on what you can change to regain momentum tomorrow.'
    if log.satisfaction_percentage < 70:
        return (
            f'You completed {log.deep_work_hours} focused hours today, but satisfaction was only {log.satisfaction_percentage}%. '
            'This may indicate shallow work or distractions. Try a stronger focus routine tomorrow.'
        )
    if log.deep_work_hours < 3:
        return 'Short deep work today. Keep your focus window consistent and aim for a stronger session tomorrow.'
    if log.satisfaction_percentage > 90:
        return 'Excellent day. Your deep work hours and satisfaction are both strong. Keep protecting this momentum.'
    return f'You completed {log.deep_work_hours} hours of focused work today. Solid progress toward your weekly goals.'


def generate_weekly_reflection(summary):
    total_hours = summary['total_hours']
    avg_satisfaction = summary['average_satisfaction']
    missed_days = summary['missed_days']
    highest = summary['highest_day']
    lowest = summary['lowest_day']
    best_satisfaction = summary['best_satisfaction_day']
    lowest_satisfaction = summary['lowest_satisfaction_day']

    lines = [
        f'This week you worked a total of {total_hours:.1f} deep work hours.',
        f'Your average satisfaction was {avg_satisfaction:.0f}%.' if summary['logs'] else 'No logs were recorded this week.',
    ]
    if missed_days:
        missed_items = ', '.join(f'{log.date.strftime("%A")} → {log.missed_reason_label}' for log in missed_days)
        lines.append(f'You missed {len(missed_days)} day(s): {missed_items}.')
    if lowest_satisfaction and lowest_satisfaction.satisfaction_percentage < 70:
        lines.append(
            f'Although you worked for {lowest_satisfaction.deep_work_hours} hours on {lowest_satisfaction.date.strftime("%A")}, '
            f'your satisfaction was below 70% at {lowest_satisfaction.satisfaction_percentage}%. '
            'This often indicates shallow work instead of meaningful deep work.'
        )
    if highest and lowest:
        lines.append(
            f'Your highest productive day was {highest.date.strftime("%A")} with {highest.deep_work_hours} hours, '
            f'and your lowest was {lowest.date.strftime("%A")} with {lowest.deep_work_hours} hours.'
        )
    if avg_satisfaction < 70:
        lines.append('Your satisfaction struggles suggest you should reduce distractions, defend focus time, and work in shorter high-quality sessions.')
    else:
        lines.append('You are building strong deep work habits. Keep planning your hardest tasks first and protecting focus blocks.')
    if total_hours < 20:
        lines.append('Next week, aim for more consistent blocks of deep work across the week rather than overloading one or two days.')
    else:
        lines.append('Your weekly volume is healthy; continue refining quality and focus consistency.')
    if missed_days:
        lines.append('Use your missed-day insights to plan recovery and keep the next week balanced.')
    if best_satisfaction:
        lines.append(f'Your best satisfaction was on {best_satisfaction.date.strftime("%A")} with {best_satisfaction.satisfaction_percentage}%. Build on that energy.')

    return '\n'.join(lines)


def get_missed_days(user, week_start=None):
    return get_weekly_logs(user, week_start).filter(deep_work_hours=0)


def get_last_week_summary(user):
    today = timezone.localdate()
    last_week_start = week_start_for_date(today) - timedelta(days=7)
    return WeeklySummary.objects.filter(user=user, week_start=last_week_start).first()

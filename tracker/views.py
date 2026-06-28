from datetime import datetime, timedelta

from django.contrib.auth.decorators import login_required
from django.urls import reverse_lazy
from django.utils import timezone
from django.utils.decorators import method_decorator
from django.views.generic import CreateView, ListView, UpdateView
from .forms import DailyLogForm
from .models import DailyLog
from .services import build_week_summary, week_start_for_date


@method_decorator(login_required, name='dispatch')
class DashboardView(ListView):
    model = DailyLog
    template_name = 'tracker/dashboard.html'
    context_object_name = 'logs'

    def parse_week_start(self):
        value = self.request.GET.get('week_start')
        if not value:
            return week_start_for_date(timezone.localdate())
        try:
            return datetime.strptime(value, '%Y-%m-%d').date()
        except ValueError:
            return week_start_for_date(timezone.localdate())

    def get_queryset(self):
        week_start = self.parse_week_start()
        return DailyLog.objects.filter(
            user=self.request.user,
            date__range=[week_start, week_start + timedelta(days=6)]
        ).order_by('date')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        week_start = self.parse_week_start()
        context['summary'] = build_week_summary(self.request.user, week_start)
        return context


@method_decorator(login_required, name='dispatch')
class DailyLogCreateView(CreateView):
    model = DailyLog
    form_class = DailyLogForm
    template_name = 'tracker/log_form.html'
    success_url = reverse_lazy('tracker:dashboard')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


@method_decorator(login_required, name='dispatch')
class DailyLogUpdateView(UpdateView):
    model = DailyLog
    form_class = DailyLogForm
    template_name = 'tracker/log_form.html'
    success_url = reverse_lazy('tracker:dashboard')

    def get_queryset(self):
        return DailyLog.objects.filter(user=self.request.user)

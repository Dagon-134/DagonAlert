from src.infrastructure.db.entities.timer import Timer
from src.infrastructure.db.entities.user import User

from apscheduler.triggers.cron import CronTrigger


class SchedulerStuff:

    def __init__(self, scheduler):
        self.scheduler = scheduler

    def add_job(self, timer, user: User, send_timer):
        job_id = f'timer_aler_{timer}_{user.tg_id}'
        time = timer.replace('m', '').replace('h', '')
        if timer == '15m':
            self.scheduler.add_job(
                send_timer, 
                CronTrigger(minute=f"*/{time}", timezone=self.scheduler.timezone), 
                args=[user.tg_id, f'Переход {time} минут'], 
                id=job_id,
                replace_existing=True
            )
        else:
            self.scheduler.add_job(
                send_timer, 
                CronTrigger(hour=f"*/{time}", timezone=self.scheduler.timezone), 
                args=[user.tg_id, f'Переход {time} часа'], 
                id=job_id,
                replace_existing=True
            )
        return job_id

    def remove_job(self, job_id):
        self.scheduler.remove_job(job_id)
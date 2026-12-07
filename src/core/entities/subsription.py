from dataclasses import dataclass
from datetime import datetime

from src.core.entities.user import User
from src.core.value_objects.subscription_level import SubscriptionLevel


@dataclass
class Subscription:
    id: str
    level: SubscriptionLevel
    user: User
    created_at: datetime
    expires_at: datetime

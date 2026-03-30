import uuid
from datetime import datetime, timedelta
import random

def generate_event_id():
    return str(uuid.uuid4())

def generate_session_id():
    return str(uuid.uuid4())

def random_time_increment(current_time):
    return current_time + timedelta(seconds=random.randint(1, 300))
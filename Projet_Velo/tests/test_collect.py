from datetime import datetime, timedelta

from velo.commands.collect import collect_once, collect_until

collect_once()
print("=== TEST UNTIL ===")

target = datetime.now() + timedelta(seconds=20)

collect_until(
    interval=5,
    target_datetime=target
)
from velo.commands.collect import collect_duration

collect_duration(
    interval=5,
    duration_seconds=15
)
from velo.commands.collect import collect_loop

collect_loop(60)
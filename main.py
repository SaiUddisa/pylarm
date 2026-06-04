import sys
import re
from datetime import datetime, timedelta
from models import Alarm
from engine import AlarmScheduler

def parse_time_input(time_str: str) -> datetime:
    """
    Parses user input into a datetime object.
    Supports relative: '+5s', '+10m', '+1h'
    Supports absolute: 'HH:MM' (24-hour format)
    """
    now = datetime.now()
    
    # Relative match, e.g. +5s, +120m
    rel_match = re.match(r'^\+(\d+)([smh])$', time_str.strip().lower())
    if rel_match:
        val = int(rel_match.group(1))
        unit = rel_match.group(2)
        if unit == 's':
            return now + timedelta(seconds=val)
        elif unit == 'm':
            return now + timedelta(minutes=val)
        elif unit == 'h':
            return now + timedelta(hours=val)
            
    # Absolute match, e.g. 14:30
    abs_match = re.match(r'^(\d{1,2}):(\d{2})$', time_str.strip())
    if abs_match:
        hour = int(abs_match.group(1))
        minute = int(abs_match.group(2))
        
        if not (0 <= hour <= 23) or not (0 <= minute <= 59):
            raise ValueError("Invalid time values. Use 0-23 for hours, 0-59 for minutes.")
            
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        # If target time is earlier today, assume they mean tomorrow
        if target <= now:
            target += timedelta(days=1)
        return target
        
    raise ValueError("Invalid time format. Use +5s, +10m, +1h or HH:MM")

def main():
    # Initialize and start the background scheduler thread
    scheduler = AlarmScheduler()
    scheduler.start()
    
    print("Welcome to PyLarm CLI!")
    print("Commands:")
    print("  add <time> [label]  (e.g. 'add +5s Test', 'add 14:30 Meeting')")
    print("  list                (Lists all alarms)")
    print("  del <id>            (Deletes an alarm by ID)")
    print("  exit                (Quits the application)")
    
    try:
        while True:
            # Non-blocking Interactive REPL loop
            try:
                cmd_line = input("\npylarm> ").strip()
            except EOFError:
                # Handles Ctrl+D gracefully
                break
                
            if not cmd_line:
                continue
                
            parts = cmd_line.split(maxsplit=2)
            command = parts[0].lower()
            
            if command == 'exit':
                print("Shutting down...")
                break
                
            elif command == 'list':
                alarms = scheduler.list_alarms()
                if not alarms:
                    print("No alarms configured.")
                else:
                    print(f"Current Alarms ({len(alarms)}):")
                    for a in alarms:
                        status = "[Triggered]" if a.is_triggered else "[Pending  ]"
                        trigger_str = a.trigger_time.strftime('%Y-%m-%d %H:%M:%S')
                        print(f"{status} {a.id[:8]}... - {trigger_str} - {a.label}")
                        
            elif command == 'add':
                if len(parts) < 2:
                    print("Usage: add <time> [label]")
                    continue
                try:
                    trigger_time = parse_time_input(parts[1])
                    label = parts[2] if len(parts) > 2 else "Alarm"
                    alarm = Alarm(trigger_time=trigger_time, label=label)
                    
                    alarm_id = scheduler.add_alarm(alarm)
                    print(f"Added alarm '{label}' for {trigger_time.strftime('%H:%M:%S')} (ID: {alarm_id[:8]})")
                except ValueError as e:
                    print(f"Error: {e}")
                    
            elif command == 'del':
                if len(parts) < 2:
                    print("Usage: del <id>")
                    continue
                
                target_id = parts[1]
                alarms = scheduler.list_alarms()
                
                # Allow partial prefix matching for convenience
                matched = [a for a in alarms if a.id.startswith(target_id)]
                if len(matched) == 0:
                    print(f"No alarm found starting with '{target_id}'")
                elif len(matched) > 1:
                    print("Ambiguous ID prefix. Please provide more characters.")
                else:
                    success = scheduler.delete_alarm(matched[0].id)
                    if success:
                        print(f"Deleted alarm {matched[0].id[:8]}")
                    else:
                        print("Failed to delete alarm.")
            else:
                print(f"Unknown command: {command}")
                
    except KeyboardInterrupt:
        # Catch Ctrl+C to terminate without stack trace
        print("\nCaught Ctrl+C, shutting down gracefully...")
    finally:
        # Ensures the background daemon thread stops securely
        scheduler.stop()
        print("Goodbye!")

if __name__ == '__main__':
    main()

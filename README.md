# PyLarm

A highly reliable, concurrent, in-memory CLI Alarm Clock application written in Python.

## Features

- **Concurrent Architecture**: Uses a multi-threaded design with a main thread for the interactive REPL and a background daemon thread for high-precision alarm scheduling.
- **Thread Safety**: Safely handles concurrent modifications to alarms using Python's `threading.Lock()`.
- **System Resiliency**: Drift-mitigation logic ensures alarms trigger immediately even if the system goes to sleep or experiences CPU throttling. 
- **Cross-Platform Audio**: Plays notification sounds on Windows, macOS, and Linux using built-in system tools (no external third-party dependencies required).

## Requirements

- Python 3.10+
- Standard library only (no `pip install` required)

## Installation & Usage

1. Clone the repository:
   ```bash
   git clone https://github.com/SaiUddisa/pylarm.git
   cd pylarm
   ```

2. Run the application:
   ```bash
   python main.py
   ```

3. Interact with the CLI using the following commands:

   - **Add an alarm (Relative time)**: 
     ```
     pylarm> add +5s Quick Timer
     pylarm> add +10m Break time
     pylarm> add +2h Meeting
     ```
   
   - **Add an alarm (Absolute time - 24hr format)**:
     ```
     pylarm> add 14:30 Sync Call
     ```
     *(If the time is earlier than the current time, it will automatically schedule for the next day).*

   - **List all alarms**:
     ```
     pylarm> list
     ```

   - **Delete an alarm**:
     ```
     pylarm> del <alarm_id>
     ```
     *(You can type just the first few characters of the UUID to delete).*

   - **Exit application**:
     ```
     pylarm> exit
     ```

## Project Structure

- `models.py`: Contains the `Alarm` dataclass representing the domain model.
- `engine.py`: Contains the `AlarmScheduler` class managing the background thread, thread locks, and audio playback.
- `main.py`: Contains the interactive non-blocking CLI REPL loop for user input.

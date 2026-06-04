import threading
import subprocess
import platform
from typing import List, Optional
from datetime import datetime
from models import Alarm

class AlarmScheduler:
    """
    Core engine managing the concurrent background scheduler thread.
    Ensures thread-safe operations on the alarms list using threading.Lock().
    """
    def __init__(self):
        self._alarms: List[Alarm] = []
        self._lock = threading.Lock()
        self._stop_event = threading.Event()
        self._worker_thread: Optional[threading.Thread] = None

    def start(self) -> None:
        """Starts the daemon background thread for evaluating alarms."""
        if self._worker_thread is None or not self._worker_thread.is_alive():
            self._stop_event.clear()
            self._worker_thread = threading.Thread(
                target=self._run_loop,
                daemon=True,
                name="AlarmSchedulerThread"
            )
            self._worker_thread.start()

    def stop(self) -> None:
        """Signals the background thread to stop cleanly."""
        self._stop_event.set()
        if self._worker_thread is not None:
            # Wait for thread to finish cleanly
            self._worker_thread.join(timeout=2.0)

    def add_alarm(self, alarm: Alarm) -> str:
        """Thread-safe addition of a new alarm."""
        with self._lock:
            self._alarms.append(alarm)
            # Keep sorted by trigger time for efficiency (optional but robust)
            self._alarms.sort(key=lambda a: a.trigger_time)
        return alarm.id

    def delete_alarm(self, alarm_id: str) -> bool:
        """Thread-safe deletion of an alarm by ID."""
        with self._lock:
            initial_count = len(self._alarms)
            self._alarms = [a for a in self._alarms if a.id != alarm_id]
            return len(self._alarms) < initial_count

    def list_alarms(self) -> List[Alarm]:
        """Returns a copy of the current alarms list in a thread-safe manner."""
        with self._lock:
            # Shallow copy to prevent concurrent mutation issues outside the lock
            return list(self._alarms)

    def _play_alarm_sound(self) -> None:
        """
        Cross-platform robust sound playback mechanism without third-party dependencies.
        Uses winsound on Windows, and common terminal players on macOS/Linux.
        Does not block execution.
        """
        try:
            if platform.system() == "Windows":
                import winsound
                # Play asynchronously
                winsound.MessageBeep(winsound.MB_ICONEXCLAMATION)
            elif platform.system() == "Darwin":
                # Default afplay on macOS
                subprocess.Popen(["afplay", "/System/Library/Sounds/Ping.aiff"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
            else:
                # Common linux players
                subprocess.Popen(["paplay", "/usr/share/sounds/freedesktop/stereo/complete.oga"], stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
        except Exception:
            # Silent failure for audio, fallback to terminal bell
            print("\a", end="", flush=True)

    def _run_loop(self) -> None:
        """
        High-precision evaluation loop ticking every 500ms.
        Uses `>= target_time` to mitigate system sleep/drift missed triggers.
        """
        while not self._stop_event.is_set():
            now = datetime.now()
            
            # Acquire lock to safely iterate and potentially modify triggered alarms
            with self._lock:
                for alarm in self._alarms:
                    # Thread-safe read and check
                    # Checking if current time is past the target time and it hasn't triggered yet
                    # This drift mitigation ensures sleeping laptops don't miss alarms
                    if now >= alarm.trigger_time and not alarm.is_triggered:
                        alarm.is_triggered = True
                        print(f"\n[ALARM TRIGGERED] {alarm.label} at {now.strftime('%H:%M:%S')}!")
                        self._play_alarm_sound()
                        # Re-prompt explicitly after interrupting
                        print("pylarm> ", end="", flush=True)
            
            # Sleep 500ms (0.5s) to yield CPU while maintaining high precision
            # Using stop_event.wait instead of time.sleep allows immediate interruption on exit
            self._stop_event.wait(0.5)

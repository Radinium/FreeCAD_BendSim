"""GUI-thread stroke animation using a Qt timer."""

from PySide import QtCore

from Kinematics.RigidMotion import set_z


class StrokeAnimator(QtCore.QObject):
    """Animate an object's placement from approach to bottom position."""

    finished = QtCore.Signal()

    def __init__(
        self,
        obj,
        start_z,
        end_z,
        duration_ms=1500,
        fps=30,
        return_to_start=True,
        parent=None,
    ):
        super().__init__(parent)
        if fps <= 0:
            raise ValueError("fps must be positive")
        self.obj = obj
        self.start_z = start_z
        self.end_z = end_z
        self.duration_ms = max(duration_ms, 1)
        self.return_to_start = return_to_start
        self._elapsed = 0
        self._phase = "down"
        self._interval = max(int(1000 / fps), 1)
        self._timer = QtCore.QTimer(self)
        self._timer.timeout.connect(self._tick)

    def start(self):
        self._elapsed = 0
        self._phase = "down"
        self._timer.start(self._interval)

    def stop(self):
        self._timer.stop()

    @staticmethod
    def _ease_in_out(t):
        return t * t * (3.0 - 2.0 * t)

    def _tick(self):
        self._elapsed += self._interval
        progress = min(self._elapsed / float(self.duration_ms), 1.0)
        eased = self._ease_in_out(progress)
        if self._phase == "down":
            z = self.start_z + (self.end_z - self.start_z) * eased
        else:
            z = self.end_z + (self.start_z - self.end_z) * eased
        self.obj.Placement = set_z(self.obj.Placement, z)

        if progress >= 1.0:
            if self._phase == "down" and self.return_to_start:
                self._phase = "up"
                self._elapsed = 0
            else:
                self._timer.stop()
                self.finished.emit()

"""Bounded local forecast from visible samples and optional delayed motor copy."""

from collections import deque


class SensoryTrend:
    """Estimate displacement relative to a short pre-action visual trend."""

    def __init__(self, action_delay_frames=None):
        if action_delay_frames is not None and not 0 < action_delay_frames < 8:
            raise ValueError(action_delay_frames)
        self.action_delay_frames = action_delay_frames
        self.history = deque(maxlen=13)
        self.relief = 0.

    def observe(self, value, motor_force):
        self.history.append((value, abs(motor_force)))
        if len(self.history) < self.history.maxlen:
            return
        older, _ = self.history[0]
        recent, _ = self.history[4]
        expected = min(1., abs(recent+2.*(recent-older)))
        relief = min(1., 6.*max(0., expected-abs(value)))
        if self.action_delay_frames is not None:
            # Only use actions from the forecast interval old enough to have
            # traveled to this sensory site. A quiet actuator closes the gate.
            actions = [self.history[i][1] for i in range(5, 13-self.action_delay_frames)]
            relief *= min(1., 2.*sum(actions)/len(actions))
        self.relief = relief

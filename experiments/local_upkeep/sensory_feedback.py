"""Bounded local forecast from visible samples and optional delayed motor copy."""

from collections import deque
import math


MOMENT_BLEND = -math.expm1(-.005/.200)


class SensoryTrend:
    """Estimate displacement relative to a short pre-action visual trend."""

    def __init__(self, action_delay_frames=None):
        if action_delay_frames is not None and not 0 < action_delay_frames < 8:
            raise ValueError(action_delay_frames)
        self.action_delay_frames = action_delay_frames
        self.history = deque(maxlen=13)
        self.relief = 0.

    def observe(self, value, motor_force):
        expected = self.observe_trend(value, motor_force)
        if expected is None:
            return
        relief = min(1., 6.*max(0., abs(expected)-abs(value)))
        if self.action_delay_frames is not None:
            # Only use actions from the forecast interval old enough to have
            # traveled to this sensory site. A quiet actuator closes the gate.
            actions = [abs(action) for action in self.delayed_actions()]
            relief *= min(1., 2.*sum(actions)/len(actions))
        self.relief = relief

    def observe_trend(self, value, motor_force):
        self.history.append((value, motor_force))
        if len(self.history) < self.history.maxlen:
            return None
        older, _ = self.history[0]
        recent, _ = self.history[4]
        return max(-1., min(1., recent+2.*(recent-older)))

    def delayed_actions(self):
        return [self.history[i][1] for i in range(5, 13-self.action_delay_frames)]


class ActionEffectTrend(SensoryTrend):
    """Fit a local signed action/residual relationship across encounters."""

    def __init__(self, action_delay_frames):
        super().__init__(action_delay_frames)
        self.action_mean = self.residual_mean = 0.
        self.action_square_mean = self.cross_mean = 0.
        self.coefficient = 0.
        self.samples = 0

    def observe(self, value, motor_force):
        expected = self.observe_trend(value, motor_force)
        if expected is None:
            return
        actions = self.delayed_actions()
        action = sum(actions)/len(actions)
        variance = max(0., self.action_square_mean-self.action_mean**2)
        covariance = self.cross_mean-self.action_mean*self.residual_mean
        self.coefficient = max(-.5, min(.5, covariance/(variance+.01)))
        forecast = expected+self.coefficient*action
        predicted = max(0., abs(expected)-abs(forecast))
        observed = max(0., abs(expected)-abs(value))
        self.relief = min(1., 6.*min(predicted, observed)) if variance >= .0025 else 0.

        # The current outcome can affect later forecasts only. Discount old
        # moments on a 200 ms timescale at the nominal 5 ms input cadence.
        blend = MOMENT_BLEND
        residual = value-expected
        self.action_mean += blend*(action-self.action_mean)
        self.residual_mean += blend*(residual-self.residual_mean)
        self.action_square_mean += blend*(action**2-self.action_square_mean)
        self.cross_mean += blend*(action*residual-self.cross_mean)
        self.samples += 1

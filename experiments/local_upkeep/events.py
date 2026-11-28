"""Local arrival and deadline simulation with positive-delay, held neighbor signals."""

import heapq
import math

from experiments.local_upkeep.run import Patch
from experiments.streaming_body.run import Actuator, LIMIT


class EventPatch:
    def __init__(self, layout, schedule="arrival", *, decay=.003, renewal_rate=.025,
                 upkeep="traffic", motor_debit=.02, adaptation_ms=None):
        if schedule not in ("arrival", "clock"):
            raise ValueError(schedule)
        if upkeep not in ("traffic", "change"):
            raise ValueError(upkeep)
        if adaptation_ms is not None and (not math.isfinite(adaptation_ms) or adaptation_ms < 0):
            raise ValueError(adaptation_ms)
        base = Patch(layout)
        self.schedule = schedule
        self.peers = [[int(j) for j in row if j < 16] for row in base.neighbor]
        self.sign = [row[mask].tolist() for row, mask in zip(base.sign, base.link)]
        self.gain = [row[mask].tolist() for row, mask in zip(base.gain, base.link)]
        # Observer controls. By default the renewed gains carry the signals
        # and the site pays for the renewal from its own reserve.
        self.shadow_gain = None
        self.charge_renewal = True
        self.gain_budget = None
        self.renewal_budget = None
        self.renewal_cuts = set()
        self.frozen_gain_sites = set()
        self.sensory_load = 0.
        self.held_sensation = None
        self.sensory_load_requested = 0.
        self.need_inbox = None
        self.sent_need = None
        self.need_messages = 0
        self.relief_baseline = None
        self.relief_previous = None
        self.eligibility = None
        self.relief_credit = False
        self.relief_upkeep_spent = 0.
        self.sensory_feedback = {}
        self.leak = base.leak.tolist()
        self.reserve = [.5]*16
        self.activity = [0.]*16
        self.adaptation_ms = adaptation_ms
        self.slow_activity = [0.]*16 if adaptation_ms else None
        self.input = [0.]*16
        self.inbox = [{peer: (0., 0.) for peer in peers} for peers in self.peers]
        self.change_history = None
        if upkeep == "change":
            # Per incoming link, store the held drive and its slow baseline.
            self.change_history = [[(0., 0.) for _ in peers] for peers in self.peers]
        self.sent = [[(0., 0.) for _ in peers] for peers in self.peers]
        self.last = [0]*16
        self.period = [round(7+8*leak) for leak in self.leak]
        self.decay = decay
        self.renewal_rate = renewal_rate
        self.motor_debit = motor_debit
        self.motor = Actuator()
        self.motor_area = self.charged_area = 0.
        self.force_since = 0
        self.time = 0
        self.queue = []
        self.batches = {}
        self.visits = self.messages = self.deadlines = self.sensor_checks = 0
        self.multi_batches = self.edge_checks = 0
        self.upkeep_spent = 0.
        self.motor_upkeep_spent = 0.
        for site in range(16):
            due = 0 if schedule == "clock" else (site*7+layout) % self.period[site]
            self.enqueue(due, (site, "deadline", None))

    def enable_sensory_load(self, rate):
        self.sensory_load = rate
        self.held_sensation = self.input.copy()

    def enable_receiver_demand(self):
        self.need_inbox = [dict.fromkeys(peers, 0.) for peers in self.peers]
        self.sent_need = [0.]*len(self.peers)

    def enable_receiver_relief(self, credit=True):
        self.enable_receiver_demand()
        self.relief_baseline = [0.]*len(self.peers)
        self.relief_previous = [0.]*len(self.peers)
        self.eligibility = [[0.]*len(peers) for peers in self.peers]
        self.relief_credit = credit

    def renewal_preferences(self, site, inbox, dt):
        peers = self.peers[site]
        if self.eligibility is None:
            if self.need_inbox is None:
                return [.02+abs(inbox[peer][1]) for peer in peers]
            return [.02+self.need_inbox[site][peer] for peer in peers]
        trace = self.eligibility[site]
        blend = -math.expm1(-dt/5.)
        for port, (drive, _) in enumerate(self.sent[site]):
            trace[port] += blend*(abs(drive)-trace[port])
        if self.relief_credit:
            return [.02+abs(inbox[peer][1])+4.*trace[port]*self.need_inbox[site][peer]
                    for port, peer in enumerate(peers)]
        return [.02+abs(inbox[peer][1]) for peer in peers]

    def publish_feedback(self, site, time, dt):
        if self.sent_need is None:
            return
        deficit = max(0., 1.-2.*self.reserve[site])
        if self.relief_baseline is None:
            feedback = deficit
        else:
            strain = .5*(abs(self.input[site])+deficit)
            previous = self.relief_previous[site]
            reference = self.relief_baseline[site]
            reference += -math.expm1(-dt/8.)*(previous-reference)
            self.relief_baseline[site] = reference
            self.relief_previous[site] = strain
            feedback = max(0., reference-strain)
            if site in self.sensory_feedback:
                feedback = max(feedback, self.sensory_feedback[site].relief)
        if abs(feedback-self.sent_need[site]) >= .02:
            self.sent_need[site] = feedback
            for peer in self.peers[site]:
                self.enqueue(time+5, (peer, "need", (site, feedback)))
                self.need_messages += 1

    def enqueue(self, time, item):
        if time not in self.batches:
            self.batches[time] = []
            heapq.heappush(self.queue, time)
        self.batches[time].append(item)

    def wake(self, site, time):
        dt = (time-self.last[site])/5.
        self.last[site] = time
        inbox = self.inbox[site]
        incoming = self.input[site] + sum(signal for signal, _ in inbox.values())
        if self.change_history is None:
            requested = dt*self.renewal_rate*sum(abs(signal) for signal, _ in inbox.values())
        else:
            history = self.change_history[site]
            # The previous drive was held throughout this interval. Integrate
            # its deviation as the baseline relaxes over 30 ms, and then latch
            # the newly arrived drive for the next interval.
            blend = -math.expm1(-dt/6.)
            support_area = 0.
            for i, peer in enumerate(self.peers[site]):
                held, baseline = history[i]
                deviation = held-baseline
                support_area += min(dt, 6.*blend*abs(deviation))
                history[i] = (inbox[peer][0], baseline+blend*deviation)
            requested = self.renewal_rate*support_area
        old = self.activity[site]
        if self.adaptation_ms is not None:
            if self.slow_activity is None:
                baseline = old
            else:
                baseline = self.slow_activity[site]
                blend = -math.expm1(-5.*dt/self.adaptation_ms)
                baseline += blend*(old-baseline)
                self.slow_activity[site] = baseline
            incoming -= .5*baseline
        target = math.tanh(self.leak[site]*old + incoming)
        # A fractional interval interpolates one nominal update. Longer
        # intervals approach its target without overshooting.
        activity = old + min(1., dt)*(target-old)
        gains = self.gain[site]
        occupancy = sum(gains)
        stock = self.reserve[site] + dt*(.003-.001*occupancy-.008*abs(old)*occupancy)
        if self.held_sensation is not None:
            exposure = dt*self.sensory_load*abs(self.held_sensation[site])
            self.sensory_load_requested += exposure
            stock -= exposure
            self.held_sensation[site] = self.input[site]
        if site == 7:
            area = self.motor_area + (time-self.force_since)*abs(self.motor.force)
            stock -= self.motor_debit*(area-self.charged_area)/(5*LIMIT)
            self.charged_area = area
        stock = min(1., max(0., stock))
        before_renewal = stock
        renewal = min(stock, requested)
        frozen = site in self.frozen_gain_sites
        if frozen or site in self.renewal_cuts:
            renewal = 0.
        if self.renewal_budget is not None:
            floor, per_tick_fraction = self.renewal_budget
            fraction = 1.-(1.-per_tick_fraction)**dt
            renewal = min(renewal, fraction*max(0., stock-floor))
        pref = self.renewal_preferences(site, inbox, dt)
        total = sum(pref)
        renewed_gains = gains if self.shadow_gain is None else self.shadow_gain[site]
        decay_factor = 1. if frozen else (1-self.decay)**dt
        if self.gain_budget is not None:
            headroom = self.gain_budget[site]-sum(renewed_gains)*decay_factor
            renewal = min(renewal, max(0., headroom))
        for i, peer in enumerate(self.peers[site]):
            remaining = renewed_gains[i]*decay_factor
            renewed_gains[i] = min(1., remaining + renewal*pref[i]/total)
            if self.charge_renewal:
                spent = renewed_gains[i]-remaining
                stock -= spent
                self.upkeep_spent += spent
                if self.relief_credit and self.eligibility[site][i]*self.need_inbox[site][peer] > 0.:
                    self.relief_upkeep_spent += spent
            signal = activity*gains[i]*self.sign[site][i]
            prev_signal, prev_activity = self.sent[site][i]
            if max(abs(signal-prev_signal), abs(activity-prev_activity)) >= .01:
                payload = (signal, activity)
                self.sent[site][i] = payload
                self.enqueue(time+5, (peer, "message", (site, payload)))
                self.messages += 1
        if site == 7:
            self.motor_upkeep_spent += before_renewal-stock
        self.activity[site] = activity
        self.reserve[site] = max(0., stock)
        self.publish_feedback(site, time, dt)
        self.visits += 1
        self.edge_checks += len(gains)

    def advance_to(self, limit):
        while self.queue and self.queue[0] <= limit:
            time = heapq.heappop(self.queue)
            awake = set()
            for site, kind, data in self.batches.pop(time):
                if kind == "deadline":
                    period = 5 if self.schedule == "clock" else self.period[site]
                    self.enqueue(time+period, (site, kind, None))
                    self.deadlines += 1
                elif kind == "message":
                    sender, payload = data
                    self.inbox[site][sender] = payload
                elif kind == "need":
                    sender, value = data
                    self.need_inbox[site][sender] = value
                elif kind == "trend_observation":
                    self.sensory_feedback[site].observe(*data)
                    continue
                else:
                    self.input[site] = data
                awake.add(site)
            self.multi_batches += int(len(awake) > 1)
            for site in sorted(awake):
                self.wake(site, time)

    def advance_inputs(self, sample):
        # Relative time since construction also supports cloned, time-shifted probes.
        now = self.time
        for site, pixel in ((0, sample.pivot_pixel), (12, sample.tip_offset_pixel)):
            self.sensor_checks += 1
            value = math.tanh(pixel/100.)
            if site in self.sensory_feedback:
                self.enqueue(now, (site, "trend_observation", (value, self.motor.force)))
            if value != self.input[site]:
                self.enqueue(now, (site, "sensor", value))
        self.advance_to(now)
        self.motor_area += (now-self.force_since)*abs(self.motor.force)
        self.force_since = now
        self.time += 5

    def force_target(self):
        return LIMIT*self.activity[7]*self.reserve[7]

    def exchange(self, sample):
        self.advance_inputs(sample)
        return self.motor.advance(self.force_target())

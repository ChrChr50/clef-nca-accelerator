import unittest
from copy import deepcopy

import numpy as np

from experiments.local_upkeep.combine import CombiningPatch
from experiments.local_upkeep.context import stimulus_trials
from experiments.local_upkeep.events import EventPatch
from experiments.local_upkeep.joint_retention import RECOVERY_HOLD, recovery
from experiments.local_upkeep.parallel_paths import ParallelPatch, make_patch
from experiments.local_upkeep.sensory_feedback import ActionEffectTrend, SensoryTrend
from experiments.local_upkeep.task_adaptation import sever_link
from experiments.organism_boundary.run import Sensation
from experiments.streaming_body.run import LIMIT


class EventTests(unittest.TestCase):
    def test_action_effect_uses_previous_encounters_and_distinguishes_signs(self):
        model = ActionEffectTrend(4)

        def encounter(action):
            model.history.clear()
            model.history.extend([(.3, action)]*12)
            model.observe(.3-.2*action, action)
            return model.relief

        self.assertEqual(encounter(.5), 0.)
        for _ in range(50):
            helpful = encounter(.5)
            harmful = encounter(-.5)
        self.assertLess(model.coefficient, 0.)
        self.assertGreater(helpful, 0.)
        self.assertEqual(harmful, 0.)

    def test_trend_observation_cannot_affect_a_wake_before_its_timestamp(self):
        patch = EventPatch(0, "clock")
        patch.sensory_feedback[0] = SensoryTrend()
        patch.enqueue(2, (0, "deadline", None))
        seen = []
        wake = patch.wake

        def inspect(site, time):
            if site == 0:
                seen.append((time, len(patch.sensory_feedback[site].history)))
            wake(site, time)

        patch.wake = inspect
        patch.time = 5
        patch.advance_inputs(Sensation(.005, 30, 0))
        self.assertIn((2, 0), seen)
        self.assertIn((5, 1), seen)

    def test_trend_counts_slowed_worsening_with_only_delayed_action_in_the_gate(self):
        ungated, gated, late = SensoryTrend(), SensoryTrend(4), SensoryTrend(4)
        for tick in range(13):
            # The final sample still worsens, but less than the prior trend.
            sample = tick*.02 if tick < 12 else .225
            ungated.observe(sample, 0.)
            gated.observe(sample, .5 if 5 <= tick <= 8 else 0.)
            late.observe(sample, .5 if tick >= 9 else 0.)
        self.assertAlmostEqual(ungated.relief, .09)
        self.assertAlmostEqual(gated.relief, ungated.relief)
        self.assertEqual(late.relief, 0.)

    def test_relief_prefers_an_outgoing_link_with_recent_drive(self):
        patch = EventPatch(0, "clock")
        patch.enable_receiver_relief()
        patch.relief_baseline[1] = patch.relief_previous[1] = .5
        patch.publish_feedback(1, 0, 0.)
        self.assertEqual(patch.need_inbox[0][1], 0.)
        patch.advance_to(5)
        self.assertAlmostEqual(patch.need_inbox[0][1], .5)
        patch.need_inbox[0][4] = .5
        first, second = (patch.peers[0].index(peer) for peer in (1, 4))
        patch.sent[0][first] = (.4, .4)
        prefs = patch.renewal_preferences(0, patch.inbox[0], 1.)
        self.assertGreater(prefs[first], prefs[second])
        self.assertAlmostEqual(prefs[second], .02)

    def test_sensory_load_charges_elapsed_exposure_to_previous_observation(self):
        patch = EventPatch(0)
        patch.enable_sensory_load(.006)
        patch.input[0] = -.7
        patch.wake(0, 5)
        self.assertEqual(patch.sensory_load_requested, 0.)
        patch.input[0] = 0.
        patch.wake(0, 10)
        self.assertAlmostEqual(patch.sensory_load_requested, .0042)

    def test_receiver_demand_arrives_after_link_delay_and_redirects_renewal(self):
        patch = EventPatch(0, "clock")
        patch.enable_receiver_demand()
        patch.reserve[1] = .2
        patch.advance_to(0)
        patch.advance_to(4)
        self.assertEqual(patch.need_inbox[0][1], 0.)
        patch.advance_to(5)
        self.assertAlmostEqual(patch.need_inbox[0][1], .6)
        patch.inbox[0][1] = (.5, .5)
        gains = patch.gain[0].copy()
        patch.wake(0, 10)
        port = patch.peers[0].index(1)
        other = patch.peers[0].index(4)
        self.assertGreater(patch.gain[0][port]-gains[port], patch.gain[0][other]-gains[other])

    def test_link_cut_clears_remote_drive_once_and_leaves_reverse_link(self):
        patch = EventPatch(0, "clock")
        patch.advance_to(0)
        patch.time = 5
        patch.inbox[7][6] = (.4, .5)
        sever_link(patch, 6, 7)
        patch.advance_to(5)
        self.assertEqual(patch.inbox[7][6], (.4, .5))
        patch.advance_to(10)
        self.assertEqual(patch.inbox[7][6], (0., 0.))
        self.assertNotIn(7, patch.peers[6])
        self.assertIn(6, patch.peers[7])

    def test_local_gain_budget_limits_total_and_allows_redistribution(self):
        patch = EventPatch(0, decay=.1, renewal_rate=.5)
        patch.gain_budget = [sum(gains) for gains in patch.gain]
        original = patch.gain[7].copy()
        patch.inbox[7][3] = (.9, .9)
        patch.wake(7, 5)
        self.assertAlmostEqual(sum(patch.gain[7]), sum(original))
        self.assertNotEqual(patch.gain[7], original)

    def test_renewal_budget_limits_spending_above_floor_at_fractional_wake(self):
        patch = EventPatch(0, renewal_rate=.5)
        patch.renewal_budget = (.20, .10)
        patch.reserve[7] = .25
        patch.inbox[7][3] = (.9, .9)
        fraction = 1.-.9**.4
        available = .25+.4*(.003-.001*sum(patch.gain[7]))
        patch.wake(7, 2)
        self.assertAlmostEqual(patch.motor_upkeep_spent, fraction*(available-.20))
        self.assertGreater(patch.reserve[7], .20)

    def test_shadow_renewal_charges_stock_without_changing_active_gain(self):
        normal = EventPatch(0)
        frozen = deepcopy(normal)
        frozen.shadow_gain = deepcopy(frozen.gain)
        waived = deepcopy(normal)
        waived.charge_renewal = False
        initial = deepcopy(normal.gain)
        for patch in (normal, frozen, waived):
            patch.inbox[7][3] = (.4, .5)
            patch.wake(7, 5)
        self.assertEqual(frozen.gain, initial)
        self.assertEqual(normal.gain, frozen.shadow_gain)
        self.assertEqual(normal.gain, waived.gain)
        self.assertEqual(normal.reserve, frozen.reserve)
        self.assertAlmostEqual(waived.reserve[7]-normal.reserve[7], normal.motor_upkeep_spent)
        self.assertGreater(normal.motor_upkeep_spent, 0.)
        self.assertEqual(waived.motor_upkeep_spent, 0.)

    def test_recovery_clock_requires_departure_before_reentry(self):
        neutral = {"state": [0., 0., 0., 0.]}
        displaced = {"state": [.20, 0., 0., 0.]}
        rows = [neutral]*(RECOVERY_HOLD+1)
        self.assertIsNone(recovery(rows, rows)["recovered_elapsed_tick"])
        kicked = rows + [displaced] + [neutral]*RECOVERY_HOLD
        result = recovery(kicked, [neutral]*len(kicked))
        self.assertEqual(result["departed_elapsed_tick"], len(rows)+1)
        self.assertEqual(result["recovered_elapsed_tick"], len(kicked))

    def test_normalized_merge_keeps_both_contributions_and_ablation_does_not_rescale(self):
        both = CombiningPatch("clock", "normal", "normalized", (1, 1))
        cart = CombiningPatch("clock", "normal", "normalized", (1, 1), mute=1)
        tip = CombiningPatch("clock", "normal", "normalized", (1, 1), mute=0)
        targets = (6., -2.)
        self.assertAlmostEqual(cart.combine(targets), 3.75)
        self.assertAlmostEqual(tip.combine(targets), -.75)
        self.assertAlmostEqual(both.combine(targets), cart.combine(targets)+tip.combine(targets))
        self.assertEqual(both.combine((0., 0.)), 0.)

    def test_duplicate_histories_share_one_actuator_at_original_force(self):
        original = make_patch("arrival", "normal", "original", None)
        parallel = ParallelPatch("arrival", "normal", "mixed", (1, 1))
        for tick in range(50):
            sample = Sensation(tick*.005, 20+tick, 40-tick)
            self.assertEqual(parallel.exchange(sample), original.exchange(sample))
        self.assertEqual(parallel.channels[0].reserve, original.reserve)
        self.assertEqual(parallel.channels[1].reserve, original.reserve)
        self.assertEqual(parallel.channels[0].time, original.time)

    def test_each_sensory_lead_in_restarts_from_same_initial_state(self):
        initial = EventPatch(9, "clock", decay=0., renewal_rate=0., motor_debit=0.)
        paired = stimulus_trials(initial, (-24, 24), ("intact",))
        single = stimulus_trials(initial, (24,), ("intact",))
        self.assertEqual([row for row in paired if row["context"] == 24], single)
        self.assertEqual(initial.time, 0)

    def test_slow_adaptation_integrates_previous_activity_over_elapsed_time(self):
        slow = EventPatch(0, adaptation_ms=50.)
        instant = EventPatch(0, adaptation_ms=0.)
        default = EventPatch(0)
        expected = .8*(1-np.exp(-.1))
        for patch in (slow, instant, default):
            patch.activity[0] = .8
            patch.input[0] = .25
            patch.wake(0, 5)
        self.assertAlmostEqual(slow.slow_activity[0], expected)
        drive = slow.leak[0]*.8+.25
        self.assertAlmostEqual(slow.activity[0], np.tanh(drive-.5*expected))
        self.assertAlmostEqual(instant.activity[0], np.tanh(drive-.4))
        self.assertAlmostEqual(default.activity[0], np.tanh(drive))

    def test_waiving_motor_debit_changes_only_stock_charge_on_same_wake(self):
        charged = EventPatch(0)
        waived = EventPatch(0, motor_debit=0.)
        for patch in (charged, waived):
            patch.motor.force = LIMIT
            patch.wake(7, 5)
        self.assertAlmostEqual(waived.reserve[7]-charged.reserve[7], .02)
        self.assertEqual(charged.gain, waived.gain)
        self.assertEqual(charged.activity, waived.activity)
        self.assertEqual(charged.motor.force, waived.motor.force)

    def test_idle_local_deadline_accounts_for_elapsed_time(self):
        patch = EventPatch(1)
        old = np.array(patch.gain[0])
        due = 1  # Initial deadline for site zero in layout one.
        patch.advance_to(due)
        np.testing.assert_allclose(patch.gain[0], old*.997**(due/5))
        self.assertAlmostEqual(patch.reserve[0], .5+(due/5)*(.003-.001*old.sum()))
        self.assertEqual(patch.messages, 0)
        self.assertLess(patch.visits, 16)

    def test_simultaneous_arrivals_and_deadline_wake_once(self):
        patch = EventPatch(0)
        patch.advance_to(0)
        time = patch.period[0]
        patch.advance_to(time-1)
        arrivals = [(0, "message", (1, (.4, .5))), (0, "message", (4, (-.1, .3)))]
        sister = deepcopy(patch)
        for item in arrivals:
            patch.enqueue(time, item)
        for item in reversed(arrivals):
            sister.enqueue(time, item)
        idle = deepcopy(sister)
        idle.batches[time] = [i for i in idle.batches[time] if i[1] != "message"]
        idle.advance_to(time)
        for trial in (patch, sister):
            trial.advance_to(time)
            self.assertEqual(trial.visits, idle.visits)
            self.assertAlmostEqual(trial.activity[0], np.tanh(.3))
            self.assertTrue(all(t >= time+5 for t, items in trial.batches.items()
                                if any(i[1]=="message" for i in items)))
        self.assertEqual(patch.gain, sister.gain)

    def test_common_clock_receives_and_merges_at_nominal_boundaries(self):
        patch = EventPatch(2, "clock")
        for tick in range(4):
            patch.exchange(Sensation(tick*.005, 50, -50))
            self.assertEqual(patch.visits, 16*(tick+1))
            self.assertTrue(all(t % 5 == 0 for t in patch.queue))
        self.assertGreater(patch.messages, 0)

    def test_change_upkeep_integrates_held_drive_without_using_future_arrivals(self):
        patch = EventPatch(0, upkeep="change")
        patch.inbox[0][1] = (.5, .5)
        patch.wake(0, 5)
        self.assertEqual(patch.upkeep_spent, 0.)

        patch.inbox[0][1] = (0., 0.)
        patch.wake(0, 10)
        expected = .025*6*.5*(1-np.exp(-1/6))
        self.assertAlmostEqual(patch.upkeep_spent, expected)
        held, baseline = patch.change_history[0][patch.peers[0].index(1)]
        self.assertAlmostEqual(baseline, expected/(.025*6))
        self.assertEqual(held, 0.)

"""Tabular Q-learning agent for adaptive enemy chase behaviour."""

import random

import numpy as np


class QLearningAgent:
    """Lightweight tabular Q-learning agent for enemy chase AI.

    Learns online during gameplay — the enemy adapts to player patterns
    instead of following fixed hardcoded rules.

    State space (~200 discrete states):
        (distance_bucket, y_delta_bucket, has_ground_ahead, player_speed_bucket)

    Actions (5):
        chase, jump, sprint, slow_down, use_ability
    """

    ACTIONS = ['chase', 'jump', 'sprint', 'slow_down', 'use_ability']

    DIST_BINS = [100, 200, 400, 600]
    Y_BINS = [-80, -30, 30, 80]
    SPEED_BINS = [3.0, 5.0, 7.0]

    def __init__(self, alpha=0.1, gamma=0.9, epsilon=0.15):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.q_table = {}
        self.prev_state = None
        self.prev_action = None
        self.prev_dist = 0.0

    @staticmethod
    def _bucket(value, bins):
        """Map a continuous value to a discrete bucket index."""
        for i, edge in enumerate(bins):
            if value < edge:
                return i
        return len(bins)

    def _state(self, dx, dy, has_ground, player_speed):
        """Convert continuous observations to a hashable state tuple."""
        return (
            self._bucket(abs(dx), self.DIST_BINS),
            self._bucket(dy, self.Y_BINS),
            int(has_ground),
            self._bucket(player_speed, self.SPEED_BINS),
        )

    def _q(self, state):
        """Return Q-values for *state*, lazily initialised to zeros."""
        if state not in self.q_table:
            self.q_table[state] = np.zeros(len(self.ACTIONS))
        return self.q_table[state]

    def choose(self, state):
        """Epsilon-greedy action selection."""
        if random.random() < self.epsilon:
            return random.randint(0, len(self.ACTIONS) - 1)
        return int(np.argmax(self._q(state)))

    def learn(self, state, reward):
        """TD(0) update: Q(s,a) <- Q(s,a) + alpha * [r + gamma * max Q(s') - Q(s,a)]"""
        if self.prev_state is not None and self.prev_action is not None:
            q_old = self._q(self.prev_state)
            q_new = self._q(state)
            q_old[self.prev_action] += self.alpha * (
                reward + self.gamma * np.max(q_new) - q_old[self.prev_action]
            )

    def step(self, dx, dy, has_ground, player_speed, on_ground, hit_obstacle, made_contact):
        """Full per-frame cycle: compute reward -> learn -> act.

        Returns an action index into ACTIONS.
        """
        state = self._state(dx, dy, has_ground, player_speed)

        reward = 0.0
        dist_now = abs(dx)
        if self.prev_dist > 0:
            reward += (self.prev_dist - dist_now) * 0.01
        if made_contact:
            reward += 5.0
        if hit_obstacle:
            reward -= 2.0
        if not on_ground and dy > 200:
            reward -= 1.0

        self.learn(state, reward)
        action_idx = self.choose(state)

        self.prev_state = state
        self.prev_action = action_idx
        self.prev_dist = dist_now
        return action_idx

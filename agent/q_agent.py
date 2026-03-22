import json
import random

from constants import ACTIONS


class QAgent:
    def __init__(
        self,
        alpha=0.1,
        gamma=0.95,
        epsilon=1.0,
        epsilon_decay=0.995,
        epsilon_min=0.01,
    ):
        self.q_table = {}

        self.alpha = alpha
        self.gamma = gamma

        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min

    def _serialize_state(self, state):
        return json.dumps(state)

    def _deserialize_state(self, state_str):
        return tuple(json.loads(state_str))

    def _get_q_values(self, state):
        if state not in self.q_table:
            self.q_table[state] = {action: 0.0 for action in ACTIONS}
        return self.q_table[state]

    def choose_action(self, state):
        if random.random() < self.epsilon:
            return random.choice(ACTIONS)

        q_values = self._get_q_values(state)
        max_q = max(q_values.values())

        best_actions = [
            action for action, value in q_values.items()
            if value == max_q
        ]
        return random.choice(best_actions)

    def update(self, state, action, reward, next_state):
        q_values = self._get_q_values(state)
        current_q = q_values[action]

        if next_state is None:
            max_next_q = 0.0
        else:
            next_q_values = self._get_q_values(next_state)
            max_next_q = max(next_q_values.values())

        new_q = current_q + self.alpha * (
            reward + self.gamma * max_next_q - current_q
        )

        q_values[action] = new_q

    def decay_epsilon(self):
        self.epsilon = max(
            self.epsilon * self.epsilon_decay,
            self.epsilon_min,
        )

    def save(self, path):
        serializable_q_table = {
            self._serialize_state(state): action_values
            for state, action_values in self.q_table.items()
        }

        with open(path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "alpha": self.alpha,
                    "gamma": self.gamma,
                    "epsilon": self.epsilon,
                    "epsilon_decay": self.epsilon_decay,
                    "epsilon_min": self.epsilon_min,
                    "q_table": serializable_q_table,
                },
                f,
                indent=2,
            )

    def load(self, path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        loaded_q_table = {}
        for state_str, action_values in data.get("q_table", {}).items():
            state = self._deserialize_state(state_str)
            loaded_q_table[state] = {
                action: float(action_values.get(action, 0.0))
                for action in ACTIONS
            }

        self.q_table = loaded_q_table
        self.alpha = data.get("alpha", self.alpha)
        self.gamma = data.get("gamma", self.gamma)
        self.epsilon = data.get("epsilon", self.epsilon)
        self.epsilon_decay = data.get("epsilon_decay", self.epsilon_decay)
        self.epsilon_min = data.get("epsilon_min", self.epsilon_min)

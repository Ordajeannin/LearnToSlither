import os
import random

from constants import ACTIONS, UP, LEFT, DOWN, RIGHT
from game.environment import SnakeEnvironment
from game.state import format_vision_for_terminal
from agent.q_agent import QAgent

from ui.pygame_ui import PygameUI

KEY_TO_ACTION = {
    "w": UP,
    "a": LEFT,
    "s": DOWN,
    "d": RIGHT,
}


def play_gui(model_path):
    env = SnakeEnvironment()
    agent = QAgent()
    ui = PygameUI(env)
    ui.run_agent_game(agent, model_path=model_path)


def manual_gui():
    env = SnakeEnvironment()
    ui = PygameUI(env)
    ui.run_manual_game()


def ask_action():
    while True:
        user_input = input("Action [wasd, x pour quitter] > ").strip().lower()

        if user_input == "x":
            return None

        if user_input in KEY_TO_ACTION:
            return KEY_TO_ACTION[user_input]

        print("Entrée invalide. Utilise w/a/s/d ou x.")


def run_manual_game():
    env = SnakeEnvironment()
    env.reset()

    while True:
        print()
        print(env.render_ascii())
        print(format_vision_for_terminal(env.get_vision()))
        print()

        action = ask_action()
        if action is None:
            print("Fin du jeu.")
            return

        _, reward, done, info = env.step(action)

        print(f"Reward: {reward} | Event: {info['event']}")

        if done:
            print(env.render_ascii())
            print("GAME OVER")
            return


def run_random_game():
    env = SnakeEnvironment()
    env.reset()

    while True:
        print()
        print(env.render_ascii())
        print(format_vision_for_terminal(env.get_vision()))
        print()

        action = random.choice(ACTIONS)
        print(f"Action aléatoire: {action}")

        _, reward, done, info = env.step(action)
        print(f"Reward: {reward} | Event: {info['event']}")

        if done:
            print(env.render_ascii())
            print("GAME OVER")
            return


def play(model_path):
    env = SnakeEnvironment()
    agent = QAgent()

    try:
        agent.load(model_path)
    except FileNotFoundError:
        print(f"Modèle introuvable: {model_path}")
        return

    agent.epsilon = 0.0

    env.reset()
    state = env.get_compact_state()

    while True:
        print()
        print(env.render_ascii())
        print(format_vision_for_terminal(env.get_vision()))
        print()

        action = agent.choose_action(state)
        _, reward, done, info = env.step(action)

        print(f"Action: {action} | Reward: {reward} | Event: {info['event']}")

        if done:
            print("GAME OVER")
            break

        state = env.get_compact_state()


def train(episodes=1000):
    env = SnakeEnvironment()
    agent = QAgent()
    max_steps_per_episode = 200
    best_reward = float("-inf")
    best_length = 0

    for episode in range(episodes):
        env.reset()
        state = env.get_compact_state()
        total_reward = 0

        while True:
            action = agent.choose_action(state)

            _, reward, done, info = env.step(action)
            next_state = env.get_compact_state() if not done else None

            agent.update(state, action, reward, next_state)

            total_reward += reward

            if done or env.steps >= max_steps_per_episode:
                break

            state = next_state

        agent.decay_epsilon()
        best_reward = max(best_reward, total_reward)
        best_length = max(best_length, info["length"])
        print(
            f"Episode {episode + 1}/{episodes} | "
            f"Reward: {total_reward:.2f} | "
            f"Length: {info['length']} | "
            f"Best reward: {best_reward:.2f} | "
            f"Best length: {best_length} | "
            f"Epsilon: {agent.epsilon:.3f}"
        )

    os.makedirs("models", exist_ok=True)
    agent.save("models/q_model.json")


def evaluate(model_path, episodes=100):
    env = SnakeEnvironment()
    agent = QAgent()

    try:
        agent.load(model_path)
    except FileNotFoundError:
        print(f"Modèle introuvable: {model_path}")
        return

    agent.epsilon = 0.0

    rewards = []
    lengths = []
    steps_list = []

    for episode in range(episodes):
        env.reset()
        state = env.get_compact_state()
        total_reward = 0

        while True:
            action = agent.choose_action(state)
            _, reward, done, info = env.step(action)

            total_reward += reward

            if done:
                rewards.append(total_reward)
                lengths.append(info["length"])
                steps_list.append(info["steps"])
                break

            state = env.get_compact_state()

    avg_reward = sum(rewards) / len(rewards)
    avg_length = sum(lengths) / len(lengths)
    avg_steps = sum(steps_list) / len(steps_list)

    print("\n=== EVALUATION ===")
    print(f"Episodes      : {episodes}")
    print(f"Average reward: {avg_reward:.2f}")
    print(f"Average length: {avg_length:.2f}")
    print(f"Max length    : {max(lengths)}")
    print(f"Average steps : {avg_steps:.2f}")


def main():
    mode = input(
        "Mode [manual/manual-gui/random/train/play/play-gui/evaluate] > "
    ).strip().lower()

    if mode == "manual":
        run_manual_game()
    elif mode == "manual-gui":
        manual_gui()
    elif mode == "random":
        run_random_game()
    elif mode == "train":
        train(episodes=1000)
    elif mode == "play":
        play("models/q_model.json")
    elif mode == "play-gui":
        play_gui("models/q_model.json")
    elif mode == "evaluate":
        evaluate("models/q_model.json", episodes=100)
    else:
        print("Mode inconnu.")


if __name__ == "__main__":
    main()

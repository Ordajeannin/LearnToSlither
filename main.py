import argparse
import os
import random

from constants import ACTIONS, DOWN, LEFT, RIGHT, UP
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


def ask_action():
    while True:
        user_input = input(
            "Action [wasd, x pour quitter] > "
        ).strip().lower()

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

    labels = [
        "danger_front",
        "danger_left",
        "danger_right",
        "dir_up",
        "dir_down",
        "dir_left",
        "dir_right",
        "apple_up",
        "apple_down",
        "apple_left",
        "apple_right",
    ]

    while True:
        print()
        print(env.render_ascii())

        vision = env.get_vision()
        print(format_vision_for_terminal(vision))

        state = env.get_compact_state()
        print("STATE:", state)

        for name, value in zip(labels, state):
            print(f"{name}: {value}")

        print()

        action = agent.choose_action(state)
        _, reward, done, info = env.step(action)

        print(
            f"Action: {action} | "
            f"Reward: {reward} | "
            f"Event: {info['event']}"
        )

        if done:
            print("GAME OVER")
            break


def play_gui(model_path):
    env = SnakeEnvironment()
    agent = QAgent()
    ui = PygameUI(env)
    ui.run_agent_game(agent, model_path=model_path)


def manual_gui():
    env = SnakeEnvironment()
    ui = PygameUI(env)
    ui.run_manual_game()


def train(episodes=1000):
    env = SnakeEnvironment()
    agent = QAgent()

    max_steps_per_episode = 200
    best_reward = float("-inf")
    best_length = 0
    checkpoints = {1, 10, 100, 1000}

    os.makedirs("models", exist_ok=True)

    for episode in range(episodes):
        env.reset()
        state = env.get_compact_state()
        total_reward = 0

        while True:
            action = agent.choose_action(state)

            _, reward, done, info = env.step(action)
            next_state = (
                env.get_compact_state() if not done else None
            )

            agent.update(state, action, reward, next_state)
            total_reward += reward

            if done or env.steps >= max_steps_per_episode:
                break

            state = next_state

        agent.decay_epsilon()

        if total_reward > best_reward:
            best_reward = total_reward
            agent.save("models/q_model_best_reward.json")

        if info["length"] > best_length:
            best_length = info["length"]
            agent.save("models/q_model_best_length.json")

        print(
            f"Episode {episode + 1}/{episodes} | "
            f"Reward: {total_reward:.2f} | "
            f"Length: {info['length']} | "
            f"Best reward: {best_reward:.2f} | "
            f"Best length: {best_length} | "
            f"Epsilon: {agent.epsilon:.3f}"
        )

        if (episode + 1) in checkpoints:
            agent.save(f"models/q_model_{episode + 1}.json")

    agent.save("models/q_model.json")


def evaluate_model(model_path, episodes=100):
    env = SnakeEnvironment()
    agent = QAgent()

    try:
        agent.load(model_path)
    except FileNotFoundError:
        print(f"Modèle introuvable: {model_path}")
        return None

    agent.epsilon = 0.0

    rewards = []
    lengths = []
    steps_list = []

    for _ in range(episodes):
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

    return {
        "episodes": episodes,
        "avg_reward": sum(rewards) / len(rewards),
        "avg_length": sum(lengths) / len(lengths),
        "max_length": max(lengths),
        "avg_steps": sum(steps_list) / len(steps_list),
    }


def compare_models(eval_episodes=100):
    model_paths = [
        "models/q_model_1.json",
        "models/q_model_10.json",
        "models/q_model_100.json",
        "models/q_model_1000.json",
        "models/q_model_best_reward.json",
        "models/q_model_best_length.json",
        "models/q_model.json",
    ]

    print()
    print("=" * 86)
    print(
        f"{'MODEL':<28}"
        f"{'AVG_REWARD':>14}"
        f"{'AVG_LEN':>12}"
        f"{'MAX_LEN':>12}"
        f"{'AVG_STEPS':>12}"
    )
    print("=" * 86)

    for model_path in model_paths:
        result = evaluate_model(
            model_path,
            episodes=eval_episodes,
        )

        if result is None:
            print(f"{model_path:<28}{'missing':>14}")
            continue

        model_name = model_path.split("/")[-1]

        print(
            f"{model_name:<28}"
            f"{result['avg_reward']:>14.2f}"
            f"{result['avg_length']:>12.2f}"
            f"{result['max_length']:>12}"
            f"{result['avg_steps']:>12.2f}"
        )

    print("=" * 86)


def build_parser():
    parser = argparse.ArgumentParser(
        description="LearnToSlither - Snake with Q-learning"
    )

    parser.add_argument(
        "--mode",
        required=True,
        choices=[
            "manual",
            "manual-gui",
            "random",
            "train",
            "play",
            "play-gui",
            "evaluate",
            "compare",
        ],
        help="Mode d'exécution",
    )

    parser.add_argument(
        "--episodes",
        type=int,
        default=1000,
        help="Nombre d'épisodes pour train/evaluate/compare",
    )

    parser.add_argument(
        "--model",
        default="models/q_model_1000.json",
        help="Chemin du modèle à charger",
    )

    return parser


def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.mode == "manual":
        run_manual_game()

    elif args.mode == "manual-gui":
        manual_gui()

    elif args.mode == "random":
        run_random_game()

    elif args.mode == "train":
        train(episodes=args.episodes)

    elif args.mode == "play":
        play(args.model)

    elif args.mode == "play-gui":
        play_gui(args.model)

    elif args.mode == "evaluate":
        result = evaluate_model(
            args.model,
            episodes=args.episodes,
        )
        if result is not None:
            print("\n=== EVALUATION ===")
            print(f"Episodes      : {result['episodes']}")
            print(f"Average reward: {result['avg_reward']:.2f}")
            print(f"Average length: {result['avg_length']:.2f}")
            print(f"Max length    : {result['max_length']}")
            print(f"Average steps : {result['avg_steps']:.2f}")

    elif args.mode == "compare":
        compare_models(eval_episodes=args.episodes)


if __name__ == "__main__":
    main()

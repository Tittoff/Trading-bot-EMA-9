import argparse
import logging

from .bot import TradingBot
from .config import load_config


def main() -> None:
    parser = argparse.ArgumentParser(description="Bot EMA 9 long/short pour OKX Demo Trading")
    parser.add_argument("--config", default="config.json", help="Chemin du fichier de configuration JSON")
    parser.add_argument("--once", action="store_true", help="Exécuter un seul cycle")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    config = load_config(args.config)
    bot = TradingBot(config)
    if args.once:
        bot.run_once()
    else:
        bot.run()


if __name__ == "__main__":
    main()

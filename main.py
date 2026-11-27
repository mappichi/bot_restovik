import logging
import os
from pathlib import Path

import vk_api
from dotenv import load_dotenv
from vk_api.longpoll import VkLongPoll, VkEventType

from messages import LONGPOLL_STARTED, TOKEN_NOT_FOUND


load_dotenv()
TOKEN = os.getenv('TOKEN')

from handlers import handle_all_messages  # noqa: E402


LOG_FILE = Path(__file__).with_suffix('.log')
logger = logging.getLogger(__name__)


def main():
    if not TOKEN:
        logger.critical(TOKEN_NOT_FOUND)
        raise ValueError(TOKEN_NOT_FOUND)
    vk_session = vk_api.VkApi(token=TOKEN)
    vk_bot = vk_session.get_api()
    longpoll = VkLongPoll(vk_session)
    logger.info(LONGPOLL_STARTED)

    for event in longpoll.listen():
        if event.type == VkEventType.MESSAGE_NEW and event.to_me:
            handle_all_messages(event, vk_bot)


if __name__ == '__main__':
    logging.basicConfig(
        level=logging.DEBUG,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(LOG_FILE, encoding='utf-8'),
        ]
    )
    main()

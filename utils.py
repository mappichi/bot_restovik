import logging

from requests.exceptions import ConnectionError
from vk_api.utils import get_random_id

from messages import MESSAGE_SEND_ERROR, MESSAGE_SEND_SUCCESS


logger = logging.getLogger(__name__)

APPLICATION_LIST_ITEM = (
    '{application_id}. {username}\n'
    'Дата начала реста: {start_date}\n'
    'Дата конца реста: {end_date}\n'
    'Причины и твинки: {reasons_and_pages}\n'
    'Статус: {status}'
)


def get_username(vk_bot, user_id):
    user = vk_bot.users.get(user_ids=user_id)[0]
    first_name = user.get('first_name')
    last_name = user.get('last_name')
    return f'{first_name} {last_name}'


def send_message(vk_bot, user_id, message, keyboard=None):
    try:
        vk_bot.messages.send(
            user_id=user_id,
            message=message,
            keyboard=keyboard,
            random_id=get_random_id()
        )
        logger.info(MESSAGE_SEND_SUCCESS)
    except ConnectionError:
        logger.exception(MESSAGE_SEND_ERROR)


def format_application(vk_bot, application):
    return APPLICATION_LIST_ITEM.format(
        application_id=application.id,
        username=get_username(vk_bot, application.user_id),
        start_date=application.start_date,
        end_date=application.end_date,
        reasons_and_pages=application.reasons_and_pages,
        status=application.status
    )


def create_list_applications(vk_bot, applications):
    return [
        format_application(vk_bot, application)
        for application in applications
    ]

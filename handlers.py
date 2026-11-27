import logging
import os

import vk_api

import messages
from database import (
    create_application, get_all_applications,
    get_application_by_application_id, get_application_by_user_id,
    update_application_status
)
from keyboard import (
    admin_keyboard, change_status_keyboard, main_keyboard,
    wait_confirmation_keyboard
)
from states import (
    admin_dialog_states, admin_selected_application, user_dialog_states,
    start_dates, end_dates, reasons_and_all_pages
)
from utils import (
    create_list_applications, format_application, get_username, send_message
)


ADMIN_IDS = [
    int(admin_id)
    for admin_id in os.getenv('ADMIN_IDS', '').split(',')
    if admin_id
]
MEMBER_IDS = [
    int(member_id)
    for member_id in os.getenv('MEMBER_IDS', '').split(',')
    if member_id
]
logger = logging.getLogger(__name__)


def handle_all_messages(event, vk_bot):
    user_id = event.user_id
    message = event.text.lower()
    if user_id in ADMIN_IDS:
        handler = handle_admin_message
        hello_message = messages.HELLO_ADMIN
        keyboard = admin_keyboard
    else:
        handler = handle_user_message
        hello_message = messages.HELLO_USER
        keyboard = main_keyboard
    if message == 'начать':
        send_message(vk_bot, user_id, hello_message, keyboard())
    else:
        handler(vk_bot, user_id, message)


def handle_user_dialog_state(dialog_state, vk_bot, user_id, message):
    reply_text = None
    if dialog_state is None:
        user_dialog_states[user_id] = 'waiting_start_date'
        reply_text = messages.REST_START_DATE
    elif dialog_state == 'waiting_start_date':
        start_dates[user_id] = message
        user_dialog_states[user_id] = 'waiting_end_date'
        reply_text = messages.REST_END_DATE.format(
            start_date=start_dates[user_id]
        )
    elif dialog_state == 'waiting_end_date':
        end_dates[user_id] = message
        user_dialog_states[user_id] = 'waiting_reasons'
        reply_text = messages.REST_REASONS_AND_PAGES.format(
            end_date=end_dates[user_id]
        )
    elif dialog_state == 'waiting_reasons':
        reasons_and_all_pages[user_id] = message
        start_date = start_dates.get(user_id)
        end_date = end_dates.get(user_id)
        reasons_and_pages = reasons_and_all_pages.get(user_id)
        application = create_application(
            user_id=user_id,
            start_date=start_date,
            end_date=end_date,
            reasons_and_pages=reasons_and_pages
        )
        user_dialog_states[user_id] = None
        send_message(
            vk_bot,
            user_id,
            messages.APPLICATION_CREATED.format(
                start_date=start_date,
                end_date=end_date,
                reasons_and_pages=reasons_and_pages
            ),
            main_keyboard()
        )
        notify_admins_about_application(
            vk_bot,
            user_id,
            application
        )
    if reply_text is not None:
        send_message(vk_bot, user_id, reply_text)


def handle_admin_dialog_state(dialog_state, vk_bot, admin_id, message):
    if (
        dialog_state is None
        or (dialog_state == 'waiting_confirmation' and message == 'нет')
    ):
        admin_dialog_states[admin_id] = 'waiting_application_id'
        send_message(
            vk_bot,
            admin_id,
            messages.SELECT_APPLICATION
        )
    elif dialog_state == 'waiting_application_id':
        admin_selected_application[admin_id] = int(message)
        application = get_application_by_application_id(
            application_id=admin_selected_application[admin_id])
        if application is None:
            send_message(
                vk_bot,
                admin_id,
                messages.APPLICATION_NOT_FOUND
            )
            admin_dialog_states[admin_id] = 'waiting_application_id'
        else:
            admin_dialog_states[admin_id] = 'waiting_confirmation'
            send_message(
                vk_bot,
                admin_id,
                messages.CONFIRM_APPLICATION.format(
                    application=format_application(vk_bot, application)
                ),
                wait_confirmation_keyboard()
            )
    elif dialog_state == 'waiting_confirmation':
        if message == 'да':
            admin_dialog_states[admin_id] = 'waiting_new_status'
            send_message(
                vk_bot,
                admin_id,
                messages.SELECT_NEW_STATUS,
                change_status_keyboard()
            )
    elif dialog_state == 'waiting_new_status':
        new_status = message
        application_id = admin_selected_application[admin_id]
        application = update_application_status(application_id, new_status)
        admin_dialog_states[admin_id] = None
        send_message(
            vk_bot,
            admin_id,
            messages.APPLICATION_STATUS_UPDATED.format(
                application_id=application_id, new_status=new_status
            ),
            admin_keyboard()
        )


def notify_admins_about_application(vk_bot, user_id, application):
    for admin_id in ADMIN_IDS:
        try:
            send_message(
                vk_bot,
                admin_id,
                messages.NEW_APPLICATION_NOTIFY.format(
                    username=get_username(vk_bot, user_id),
                    start_date=application.start_date,
                    end_date=application.end_date,
                    reasons_and_pages=application.reasons_and_pages
                )
            )
        except vk_api.exceptions.ApiError as error:
            if error.code == 901:
                logger.warning(
                    messages.NOTIFY_ADMIN_ERROR.format(admin_id=admin_id)
                )
                continue


def handle_user_message(vk_bot, user_id, message):
    dialog_state = user_dialog_states.get(user_id)
    if message == 'рест' and user_id not in MEMBER_IDS:
        send_message(
            vk_bot,
            user_id,
            messages.NOT_IN_CHAT
        )
    elif message == 'статус заявки':
        application = get_application_by_user_id(user_id)
        reply_text = (
            messages.NO_ACTIVE_APPLICATION
            if application is None
            else messages.APPLICATION_STATUS.format(
                status=application.status
            )
        )
        send_message(
            vk_bot,
            user_id,
            reply_text,
            main_keyboard()
        )
    elif message == 'рест' or dialog_state is not None:
        handle_user_dialog_state(
            dialog_state,
            vk_bot,
            user_id,
            message
        )


def handle_admin_message(vk_bot, user_id, message):
    dialog_state = admin_dialog_states.get(user_id)
    if message == 'все заявки':
        applications = get_all_applications()
        reply_text = (
            messages.NO_APPLICATIONS
            if not applications
            else messages.APPLICATIONS_LIST.format(
                applications_list='\n\n'.join(
                    create_list_applications(vk_bot, applications)
                )
            )
        )
        send_message(
            vk_bot,
            user_id,
            reply_text,
            admin_keyboard()
        )
    elif message == 'изменить статус заявки' or dialog_state is not None:
        handle_admin_dialog_state(
            dialog_state,
            vk_bot,
            user_id,
            message
        )

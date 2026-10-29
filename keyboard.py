from vk_api.keyboard import VkKeyboard, VkKeyboardColor


def main_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button('Рест', color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button('Статус заявки', color=VkKeyboardColor.PRIMARY)
    return keyboard.get_keyboard()


def admin_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button('Все заявки', color=VkKeyboardColor.PRIMARY)
    keyboard.add_line()
    keyboard.add_button(
        'Изменить статус заявки', color=VkKeyboardColor.PRIMARY
    )
    return keyboard.get_keyboard()


def change_status_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button('На рассмотрении', color=VkKeyboardColor.SECONDARY)
    keyboard.add_line()
    keyboard.add_button('Принято', color=VkKeyboardColor.POSITIVE)
    keyboard.add_line()
    keyboard.add_button('Отклонено', color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()


def wait_confirmation_keyboard():
    keyboard = VkKeyboard(one_time=True)
    keyboard.add_button('Да', color=VkKeyboardColor.POSITIVE)
    keyboard.add_line()
    keyboard.add_button('Нет', color=VkKeyboardColor.NEGATIVE)
    return keyboard.get_keyboard()

import os
from datetime import datetime, timedelta

from playwright.sync_api import expect

BASE_URL = os.getenv("BASE_URL")

VALID_NAME = "Иван"
VALID_SURNAME = "Иванов"
VALID_ADDRESS = "Москва, ул. Ленина, 1"
VALID_PHONE = "+79991234567"
METRO_STATION = "Сокол"


def open_order_form(page):
    """Открывает форму заказа и закрывает плашку про куки."""
    page.goto(f"{BASE_URL}/order")
    page.get_by_role("button", name="да все привыкли").click()


def fill_customer_form(page, name, surname, address, phone):
    """Заполняет поля первой страницы формы «Для кого самокат»."""
    page.get_by_placeholder("* Имя").fill(name)
    page.get_by_placeholder("* Фамилия").fill(surname)
    page.get_by_placeholder("* Адрес: куда привезти заказ").fill(address)
    page.get_by_placeholder("* Телефон: на него позвонит курьер").fill(phone)


def click_next(page):
    """Переходит на вторую страницу формы."""
    page.get_by_role("button", name="Далее").click()


def test_successful_order(page):
    delivery_date = (datetime.now() + timedelta(days=1)).strftime("%d.%m.%Y")

    open_order_form(page)
    fill_customer_form(page, VALID_NAME, VALID_SURNAME, VALID_ADDRESS, VALID_PHONE)
    page.get_by_placeholder("* Станция метро").fill(METRO_STATION)
    page.get_by_text(METRO_STATION, exact=True).click()
    click_next(page)

    page.get_by_placeholder("* Когда привезти самокат").fill(delivery_date)
    page.keyboard.press("Enter")
    page.get_by_text("* Срок аренды").click()
    page.get_by_role("option", name="сутки", exact=True).click()
    # На странице две кнопки «Заказать»: в шапке и в форме. Нужна последняя, в форме
    page.get_by_role("button", name="Заказать").last.click()
    page.get_by_role("button", name="Да", exact=True).click()

    expect(page.get_by_text("Заказ оформлен")).to_be_visible()


def test_empty_required_field(page):
    open_order_form(page)
    fill_customer_form(page, "", VALID_SURNAME, VALID_ADDRESS, VALID_PHONE)
    click_next(page)

    expect(page.get_by_text("Введите корректное имя")).to_be_visible()


def test_invalid_phone_format(page):
    open_order_form(page)
    fill_customer_form(page, VALID_NAME, VALID_SURNAME, VALID_ADDRESS, "123")
    click_next(page)

    expect(page.get_by_text("Введите корректный номер")).to_be_visible()
import os
from datetime import datetime, timedelta

from playwright.sync_api import expect

BASE_URL = os.getenv("BASE_URL")


def test_successful_order(page):
    delivery_date = (datetime.now() + timedelta(days=1)).strftime("%d.%m.%Y")

    page.goto(f"{BASE_URL}/order")
    page.get_by_role("button", name="да все привыкли").click()

    # Страница 1: «Для кого самокат»
    page.get_by_placeholder("* Имя").fill("Иван")
    page.get_by_placeholder("* Фамилия").fill("Иванов")
    page.get_by_placeholder("* Адрес: куда привезти заказ").fill("Москва, ул. Ленина, 1")
    page.get_by_placeholder("* Станция метро").fill("Сокол")
    page.get_by_text("Сокол", exact=True).click()
    page.get_by_placeholder("* Телефон: на него позвонит курьер").fill("+79991234567")
    page.get_by_role("button", name="Далее").click()

    # Страница 2: «Про аренду»
    page.get_by_placeholder("* Когда привезти самокат").fill(delivery_date)
    page.keyboard.press("Enter")
    page.get_by_text("* Срок аренды").click()
    page.get_by_role("option", name="сутки", exact=True).click()
    # На странице две кнопки «Заказать»: в шапке и в форме. Нужна последняя, в форме
    page.get_by_role("button", name="Заказать").last.click()
    page.get_by_role("button", name="Да", exact=True).click()

    expect(page.get_by_text("Заказ оформлен")).to_be_visible()


def test_empty_required_field(page):
    page.goto(f"{BASE_URL}/order")

    page.get_by_placeholder("* Фамилия").fill("Иванов")
    page.get_by_placeholder("* Адрес: куда привезти заказ").fill("Москва, ул. Ленина, 1")
    page.get_by_placeholder("* Телефон: на него позвонит курьер").fill("+79991234567")
    page.get_by_role("button", name="Далее").click()

    expect(page.get_by_text("Введите корректное имя")).to_be_visible()


def test_invalid_phone_format(page):
    page.goto(f"{BASE_URL}/order")

    page.get_by_placeholder("* Имя").fill("Иван")
    page.get_by_placeholder("* Фамилия").fill("Иванов")
    page.get_by_placeholder("* Адрес: куда привезти заказ").fill("Москва, ул. Ленина, 1")
    page.get_by_placeholder("* Телефон: на него позвонит курьер").fill("123")
    page.get_by_role("button", name="Далее").click()

    expect(page.get_by_text("Введите корректный номер")).to_be_visible()
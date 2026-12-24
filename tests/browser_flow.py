from playwright.sync_api import sync_playwright
from pathlib import Path
import os

Path("browser-output").mkdir(exist_ok=True)
with sync_playwright() as pw:
    browser = pw.chromium.launch(
        executable_path=os.getenv("CHROMIUM"), args=["--no-sandbox"]
    )
    p = browser.new_page(viewport={"width": 1440, "height": 960})
    p.set_default_timeout(5000)
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on("console", lambda e: errors.append(e.text) if e.type == "error" else None)

    def goto(path):
        p.goto("http://127.0.0.1:8776" + path)
        p.wait_for_selector("header")

    def click(t):
        p.get_by_text(t, exact=True).first.click()

    def shot(name):
        p.wait_for_timeout(320)
        for w in [360, 390, 768, 1024, 1280, 1440]:
            p.set_viewport_size({"width": w, "height": 960})
            p.wait_for_timeout(90)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"), (
                name,
                w,
            )
            assert p.evaluate(
                "Array.from(document.images).every(x=>x.naturalWidth>0)"
            ), name
            if w == 390:
                p.screenshot(path="browser-output/" + name + ".png")
        p.screenshot(path="screenshots/" + name + ".png")
        print(name, flush=True)

    goto("/")
    p.get_by_label("Пауза").click()
    shot("home")
    click("Вся афиша")
    shot("catalog")
    p.fill("input[type=search]", "горизонт")
    assert p.locator("article").count() == 1
    p.get_by_label("Возраст").select_option("16+")
    assert p.locator("article").count() == 0
    click("Сбросить")
    p.get_by_label("Формат").select_option("IMAX")
    assert 0 < p.locator("article").count() <= 10
    click("Сбросить")
    p.get_by_label("Жанр").select_option("Мультфильм")
    assert p.locator("article").count() == 2
    click("Сбросить")
    p.get_by_label("Сортировка").select_option("Длительность")
    assert p.locator("article h3").first.inner_text() == "Лисёнок Тико"
    click("Сбросить")
    p.locator("article a").first.click()
    shot("movie")
    click("Завтра")
    p.locator(".line").first.click()
    hall = p.url
    p.locator(".seat:enabled").nth(14).click()
    p.locator(".seat:enabled").nth(15).click()
    p.locator(".picks button").first.click()
    assert p.locator(".picks button").count() == 1
    p.locator(".seat:enabled").nth(14).click()
    p.mouse.move(0, 0)
    shot("hall")
    click("Продолжить")
    click("Войти как демо-зритель")
    p.wait_for_selector("aside button:enabled")
    shot("confirm")
    click("Подтвердить")
    p.wait_for_selector(".ticket")
    p.reload()
    p.wait_for_selector(".ticket")
    shot("ticket")
    assert p.locator(".stub svg").count() == 1
    other = browser.new_page()
    other.goto(hall)
    other.wait_for_selector(".seat:disabled")
    assert other.locator(".seat:disabled").count() == 2
    p.pdf(path="browser-output/ticket.pdf")
    p.locator(".actions a").first.click()
    shot("history")
    click("Отменить заказ")
    click("Да, освободить места")
    p.wait_for_selector('.stub:has-text("Отменён")')
    other.wait_for_selector(".seat:disabled", state="detached", timeout=18000)
    other.close()
    goto(hall.replace("http://127.0.0.1:8776", ""))
    p.wait_for_selector(".seat")
    assert p.locator(".seat:disabled").count() == 0
    goto("/times")
    shot("schedule")
    goto("/profile")
    click("Выйти")
    click("Зарегистрироваться")
    p.fill("[name=name]", "Зритель")
    from uuid import uuid4

    p.fill("[name=email]", uuid4().hex + "@example.com")
    p.fill("[name=password]", "Example123")
    click("Создать аккаунт")
    click("Выйти")
    p.fill("[name=email]", "admin@lumi.kz")
    p.fill("[name=password]", "Cinema26admin")
    click("Войти")
    click("Администрирование")
    p.wait_for_selector(".metrics h2")
    shot("admin")
    print(errors)
    assert not errors

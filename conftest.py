import base64
from datetime import datetime
from pathlib import Path
from time import strftime
from typing import Iterator

import pytest
from playwright.sync_api import sync_playwright, Browser, BrowserContext
from pytest_metadata.plugin import metadata_key
from slugify import slugify

import helper
from helper import CustomPage
from settings import ROOT_PATH


@pytest.fixture(scope="session", autouse=True)
def setup_and_teardown(request):

    print("setup_and_teardown")  # TODO
    print("測試開始時間:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    yield
    print("測試結束時間:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))


# ====================================
# | 瀏覽器 |
# ====================================
@pytest.fixture(scope="class")
def create_browser(request) -> Iterator[Browser]:
    """每個測試 class 建立一個獨立的瀏覽器實例"""

    with sync_playwright() as p:
        br = p.chromium.launch(headless=False)
        request.cls.br = br
        yield br
        br.close()


@pytest.fixture(scope="class")
def create_context(request, create_browser) -> Iterator[BrowserContext]:
    """每個測試 class 建立一個獨立的瀏覽器上下文"""

    br_ctx = create_browser.new_context()

    # 把 context 存到 class 內，讓 setup_class() 也能用
    request.cls.br_ctx = br_ctx

    yield br_ctx
    br_ctx.close()


@pytest.fixture(scope="class")
def create_page(request, create_context) -> Iterator[CustomPage]:
    """每個測試 class 建立共用的 page"""

    print("create_page")  # TODO
    page = create_context.new_page()
    page.set_default_timeout(10000)
    page.set_viewport_size({"width": 1920, "height": 1080})

    # 將 pytest 的 request 物件傳入 CustomPage
    custom_page = CustomPage(page)
    request.cls.page = custom_page

    yield custom_page
    custom_page.close()


# ====================================
# | pytest-htlm相關設定 |
# ====================================
def pytest_collection_modifyitems(items):
    """
    讓測試名稱支援中文
    """

    print("pytest_collection_modifyitems")  # TODO
    for item in items:
        item.name = item.name.encode("utf-8").decode("unicode-escape")  # 用例名稱
        item._nodeid = item.nodeid.encode("utf-8").decode("unicode-escape")  # 用例節點


def pytest_configure(config):
    print("pytest_configure")  # TODO
    config.stash[metadata_key].clear()
    config.stash[metadata_key]["開始時間"] = strftime("%Y-%m-%d %H:%M:%S")


@pytest.hookimpl(tryfirst=True)
def pytest_sessionfinish(session):

    print("pytest_sessionfinish")  # TODO
    end_time = strftime("%Y-%m-%d %H:%M:%S")
    session.config.stash[metadata_key]["結束時間"] = end_time
    start_time = session.config.stash[metadata_key].get("開始時間", "")

    elapsed_time = datetime.strptime(end_time, "%Y-%m-%d %H:%M:%S") - datetime.strptime(
        start_time, "%Y-%m-%d %H:%M:%S"
    )
    hours = elapsed_time.seconds // 3600
    minutes = (elapsed_time.seconds % 3600) // 60
    seconds = elapsed_time.seconds % 60

    session.config.stash[metadata_key]["執行時間"] = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
    del session.config.stash[metadata_key]["Base URL"]


@pytest.hookimpl(optionalhook=True)
def pytest_html_report_title(report):
    """修改報告標題"""

    print("pytest_html_report_title")  # TODO
    report.title = "Allen的自動化測試報告"


@pytest.hookimpl(tryfirst=True)
def pytest_html_results_summary(prefix):

    print("pytest_html_results_summary")  # TODO
    prefix.extend(
        [
            helper.text_to_html(tag="p", text="單位: QA"),
            helper.text_to_html(tag="p", text="人員: Allen"),
        ]
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item):

    print(f"{'='*50}pytest_runtest_makereport{'='*50}")  # TODO
    pytest_html = item.config.pluginmanager.getplugin("html")
    print(f'{pytest_html=}')
    outcome = yield
    screen_file = ''
    extra_html = ''
    report = outcome.get_result()
    print(f'{report=}')
    extra = getattr(report, "extra", [])
    print(f'{extra=}')
    if report.when == "call":
        print(f'{item.funcargs=}')
        if report.failed and "create_page" in item.funcargs:
            page = item.funcargs["create_page"]
            # screenshot_dir = Path(f"{ROOT_PATH}/screenshots")
            # screenshot_dir.mkdir(exist_ok=True)
            # screen_file = str(screenshot_dir / f"{slugify(item.nodeid)}.png")
            # page.screenshot(path=screen_file)
            image_bytes = page.screenshot()
            encoded = base64.b64encode(image_bytes).decode('utf-8')
            # extra_html = f'<div class="media">\
            #   <div class="media-container">\
            #       <div class="media-container__nav--left">&lt;</div>\
            #       <div class="media-container__viewport">\
            #         <img src="data:image/png;base64,{encoded}" alt="screenshot" style="width:300px;"/>\
            #         <video controls="" class="hidden">\
            #           <source src="" type="video/mp4">\
            #         </video>\
            #       </div>\
            #       <div class="media-container__nav--right">&gt;</div>\
            #     </div>\
            #     <div class="media__name">Image</div>\
            #     <div class="media__counter">1 / 2</div>\
            # </div>'
            # extra_html = f'<div><img src="data:image/png;base64,{encoded}" alt="screenshot" style="width:300px;"/></div>'
        xfail = hasattr(report, "wasxfail")
        if (report.skipped and xfail) or (report.failed and not xfail):
            # add the screenshots to the html report
            extra.append(pytest_html.extras.image(encoded))
            extra.append(pytest_html.extras.image(encoded))
            # extra.append(pytest_html.extras.html(extra_html))
    report.extras = extra

    report.description = str(item.function.__doc__)


def pytest_html_results_table_header(cells):
    """處理測試報告的欄位"""

    print("pytest_html_results_table_header")
    # 第三欄插入描述欄位
    cells.insert(0, helper.text_to_html(tag="th", text="描述", class_="sortable desc", col="desc"))


def pytest_html_results_table_row(report, cells):
    """處理測試報告的行"""

    # 第三欄描述，內容顯示測試func的描述
    cells.insert(0, helper.text_to_html(tag="th", text=report.description))

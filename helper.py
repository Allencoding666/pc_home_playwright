import os
import re
from datetime import datetime

import yaml
from playwright.sync_api import Page
from lxml.html import builder
from lxml import html

from settings import ROOT_PATH


class CustomPage(Page):
    def __init__(self, page: Page):
        super().__init__(page._impl_obj)
        self._page = page
        self._img_count = 1

    def cp_screenshot(self, *args, img_name="", **kwargs):
        os.makedirs("screenshots", exist_ok=True)

        if "path" not in kwargs:
            if not img_name:
                img_name = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
            kwargs["path"] = f"screenshots/{img_name}_({self._img_count}).png"
        else:
            kwargs["path"] = re.sub(
                r"\.(?=[^.]+$)", f"_({self._img_count}).", kwargs["path"]
            )

        self._img_count += 1

        return self._page.screenshot(*args, **kwargs)


def get_test(test_id: str):
    with open("test_id_list.yaml", "r") as f:
        test_id_list = yaml.safe_load(f)

    test_info = test_id_list.get(test_id)

    if test_info is None:
        raise ValueError(f"找不到測試 ID '{test_id}' 的相關資訊")

    test_platform = re.search(r"^(.*?)Test", test_id).group(1)

    return test_platform, test_info


def get_test_data(test_platform: str, file_name: str):
    try:
        with open(
            f"{ROOT_PATH}/test_data/{test_platform}/{file_name}.yaml",
            "r",
            encoding="utf-8",
        ) as yaml_file:
            yaml_data = yaml.safe_load(yaml_file)

        return yaml_data
    except FileNotFoundError:
        print(
            f'Error: "{ROOT_PATH}/test_data/{test_platform}/{file_name}.yaml" not found.'
        )
        return {}
    except yaml.YAMLError as e:
        print(
            f"Error parsing {ROOT_PATH}/test_data/{test_platform}/{file_name}.yaml: {e}"
        )
        return {}


def text_to_html(tag: str, text: str, **attributes) -> str:
    """
    產生 HTML 標籤字串，支援標籤內容與屬性。

    Args:
        tag (str): HTML 標籤名稱 (例如 'p', 'th')。
        text (str): 元素的內文。
        **attributes: 任意 HTML 屬性，例如 class、id 等。

    Returns:
        str: 產生的 HTML 字串。
    """
    element = getattr(builder, tag.upper())(text, **attributes)

    return html.tostring(element, encoding="unicode")

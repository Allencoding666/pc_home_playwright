import time
from datetime import datetime

import pytest
from playwright.sync_api import expect

from helper import get_test_data
from pages import *

PC_HOME_DATA = get_test_data(test_platform="client", file_name="pc_home")
PC_HOME_SUCCESS_DATA = PC_HOME_DATA["success_data"]


@pytest.fixture(scope="class", autouse=True)
def init_work(request, create_page):
    request.cls.pc_home = PcHome(create_page)


@pytest.mark.usefixtures("init_work")
class TestPcHome:
    """測試PChome頁面"""

    pc_home: PcHome

    @pytest.mark.parametrize(
        "data", PC_HOME_SUCCESS_DATA, ids=lambda data: data["test_params"]["name"]
    )
    def test_success_pc_home(self, data):
        """PChome的success流程測試"""

        print(f"keyword: {data['test_info']['keyword']}")
        self.pc_home.go_to_pc_home()
        time.sleep(1)
        assert False

        # self.pc_home.go_to_pc_home()
        # self.pc_home.close_pop_up()
        # self.pc_home.search_product(keyword=data["test_info"]["keyword"])

    # def test_search_product(self):
    #     """搜尋產品"""
    #     self.pc_home.search_product()

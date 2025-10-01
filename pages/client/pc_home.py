from helper import CustomPage


class PcHome:

    def __init__(self, page: CustomPage):
        self.page = page

    def go_to_pc_home(self, url="https://24h.pchome.com.tw/"):
        self.page.goto(url)

    def close_pop_up(self):
        """關閉彈出視窗"""

        close_button = self.page.locator('//button[@aria-label="close button"]')
        if close_button.is_visible(timeout=3000):
            close_button.click()

    def search_product(self, keyword: str = "手機"):
        """搜尋產品

        Args:
            keyword: 搜尋關鍵字

        Returns:
            None
        """
        self.page.locator('//input[@type="search"]').fill(keyword)
        self.page.locator('//button[@data-regression="header_search_button"]').click()
        self.page.wait_for_load_state("load")
        self.page.cp_screenshot()

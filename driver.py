from selenium import webdriver

class CreateDriver:
    def __init__(self):
        self.options = webdriver.ChromeOptions()
        self.options.add_experimental_option("detach", True)
        self.options.add_argument("--headless")

    def create_driver(self):
        driver = webdriver.Chrome(
            options=self.options
        )
        return driver
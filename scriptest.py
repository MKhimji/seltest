import re
from selenium import webdriver
from selenium.webdriver.common.keys import Keys

CHROME_OPTIONS = webdriver.ChromeOptions()
CHROME_OPTIONS.add_argument('--headless')
CHROME_OPTIONS.add_argument('--no-sandbox')
CHROME_OPTIONS.add_argument('--disable-dev-shm-usage')

def f():
    browser = webdriver.Chrome(options=CHROME_OPTIONS)
    url = 'https://www.racingpost.com/results/34/ludlow/2019-11-14/742243'
    browser.get(url)
    r = browser.find_elements_by_xpath(
        "//span[contains(@class, 'rp-horseTable__pos__length')]"
        )
    for ru in r:
        print(ru.text)

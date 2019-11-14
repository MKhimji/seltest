import re
from itertools import combinations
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
    distance_beaten = browser.find_elements_by_xpath(
        "//span[contains(@class, 'rp-horseTable__pos__length')]"
        )
    # for ru in r:
    #     print(ru.text)
    runners_in_results_href = browser.find_elements_by_xpath(
        "//a[contains(@class, 'rp-horseTable__horse__name')]"
        )
    result_runners = []
    for runner in runners_in_results_href:
        result_runners.append(runner)
    for distance in distance_beaten:
        result_runners.extend(distance)
    for p in result_runners:
        combinations(result_runners)
    print(zip(*p))

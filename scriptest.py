import re
from itertools import combinations
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from fractions import Fraction
from unidecode import unidecode
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

# def firsttwo(string):
#     return [:2]
def f():
    browser = webdriver.Chrome(options=options)
    # url = 'https://www.racingpost.com/racecards/35/market-rasen/2020-02-16/749477/'
    # url = 'https://www.racingpost.com/results/84/uttoxeter/2020-02-08/748627'
    url = 'https://www.racingpost.com/results/211/longchamp/2019-10-27/743695'
    browser.get(url)
    r = browser.find_elements_by_xpath(
            "//a[contains(@class, 'rp-horseTable__horse__name')]"
            )
    for i in r:
        new = (i.text).rsplit(" ", 1)[0]
        print(new)

def yy():
    browser = webdriver.Chrome(options=CHROME_OPTIONS)
    url = 'https://www.racingpost.com/profile/horse/801004/duhallowcountry/form'
    browser.get(url)
    finishing_positions = []
    results_list = []
    results = browser.find_elements_by_xpath(
        "//a[contains(@href, '/results/')]")
    finishing_position = browser.find_elements_by_css_selector(
            'strong'
                   )
    for pos in finishing_position:
        finishing_positions.append(pos.text)
    for res in results:
        result_href = res.get_attribute("href")
        results_list.append(result_href)
        results_list_without_string = [ 
                j for j in results_list
                if "fullReplay-profiles" not in j 
                if len(j) > 35
                ]
    seen = set()
    unique_results = [x for x in results_list_without_string if not (x in seen or seen.add(x))]
    href_and_pos = zip(unique_results, finishing_positions)
    href_and_pos_list = list(href_and_pos)
    return href_and_pos_list




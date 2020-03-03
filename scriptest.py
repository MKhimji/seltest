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
    url = 'https://www.racingpost.com/results/84/uttoxeter/2020-02-08/748627'
    browser.get(url)
    form_table = WebDriverWait(browser, 10).until(lambda x: x.find_element_by_xpath(
            "//table[contains(@class, "
            "'rp-horseTable__table ng-scope' "
            ")]"
            ))
    comments = []
    for row in form_table.find_elements_by_xpath(
            ".//tr[@class='rp-horseTable__commentRow']"
        ):
        form_line = ([td.text for td in row.find_elements_by_xpath(
            ".//td"
            )])
        comments.append(form_line)
    return comments
    # b = browser.find_element(By.XPATH, '//table/tbody')
    # for row in b.find_elements(By.XPATH, ".//tr[@class='rp-horseTable__commentRow']"):
    #     print(row.text)
    #     form_line = ([td.text for td in row.find_elements(By.XPATH, ".//td[@colspan='11']")])
    #     return form_line
    # i = initial_racecard_distance.text
    # b = str(i).replace("f", "")
    # kk = unidecode(b).split()
    # kk2 = kk[0].replace("m", ".")
    # return float(kk2)
    # b = Fraction(i) for i in unidecode
    # distances_beaten = []
    # result_runners = []   
    # finishing_positions = []
    # finishing_position = browser.find_elements_by_xpath("//span[contains(@class, 'rp-horseTable__pos__number')]")
    # for pos in finishing_position:
    #     finishing_positions.append(pos.text)
    # for runner in runners_in_results_href:
    #     result_runners.append(runner.text)
    # for distance in distance_beaten:
    #     distances_beaten.append(distance.text)
    # # new_list = [result_runners[0] + "," + " " + result_runners[1] + " " + ":" + " " +  distances_beaten[1]]
    # # q = distances_beaten[0:6]
    # # return q
    # al = zip(result_runners, finishing_positions)
    # al_list = list(al)
    # return al_list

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




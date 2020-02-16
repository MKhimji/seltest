import re
from itertools import combinations
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from fractions import Fraction
from unidecode import unidecode
options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

# def firsttwo(string):
#     return [:2]
def f():
    browser = webdriver.Chrome(options=options)
    # url = 'https://www.racingpost.com/racecards/35/market-rasen/2020-02-16/749477/'
    url = 'https://www.racingpost.com/racecards/8/carlisle/2020-02-17/749483/' 
    browser.get(url)
    distance_beaten = browser.find_elements_by_xpath(
        "//span[contains(@class, 'rp-horseTable__pos__length')]"
        )
    runners_in_results_href = browser.find_elements_by_xpath(
        "//a[contains(@class, 'rp-horseTable__horse__name')]"
        )
    initial_racecard_distance = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav" 
            "> div > main > section > div.RC-cardHeader"
            "> div.RC-cardHeader__courseDetails.RC-cardHeader__course"
            "Details--desktop > strong"
        )
    return initial_racecard_distance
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




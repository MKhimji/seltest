from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from collections import Counter

chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)

browser.get('https://www.racingpost.com/racecards/394/southwell-aw/2019-10-16/740167')

window_before = browser.window_handles[0]
print(window_before)

elements = browser.find_elements_by_xpath("//a[contains(@class, 'RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')]")
runners = []

def find_profile_hrefs():
    for el in elements:
        x=el.get_attribute("href")
        runners.append(x)
        browser.execute_script("window.open()")
    no_of_runners=len(runners)
    print("No of runners:", no_of_runners)
    i=1
    n=0
    results_list=[]
    while i <= no_of_runners:
        browser.switch_to.window(browser.window_handles[i])
        browser.get(runners[n])
        results = browser.find_elements_by_xpath("//a[contains(@href, '/results/')]")

        for res in results:
            x=res.get_attribute("href")
            results_list.append(x)
        i+=1
        n+=1
# There are 2 links to the same result page on each runners profile, so we
# want to create a list from a of all links which have a count of greater
# than 2 since if there are 3 links to the same result it means that 2 runners
# have participated in the same race
    a = [j for j in results_list if not "fullReplay-profiles" in j]
    b = set([im for im in a if a.count(im) > 2])
    return b


























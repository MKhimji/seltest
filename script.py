from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys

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
        a = [j for j in results_list if not "fullReplay-profiles" in j]
        # need to convert list : a, to a set : a_set because
        # results variable above gets urls with /results/ and their are
        # 2 links for each result and some more so to get the distinct
        # ones we convert the list to a set.But then the problem becomes that after
        # incrementing i, n, the operation of converting the list to a set
        # means that the hrefs of the results of two different runners are excluded since
        # a set operation removes any duplicates
        # a_set = set(a)
        uniq = []

        for q in a:
                 if q not in uniq:
                    uniq.append(q)

        i+=1
        n+=1
    return uniq

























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
        a_set = set(a)
	uniq = []
	for x in a:
    		if x not in a_set:
        		uniq.append(x)
        		a_set.add(x)

        i+=1
        n+=1
        yield a_set
        if n > 12:
            print("lol")
























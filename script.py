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
        # a = [j for j in results_list if not "fullReplay-profiles" in j]
        # d = Counter(a)
        # gres = [k for k,v in d.items() if v > 1]

        # need to convert list : a, to a set : a_set because
        # results variable above gets urls with /results/ and their are
        # 2 links for each result and some more so to get the distinct
        # ones we convert the list to a set.But then the problem becomes that after
        # incrementing i, n, the operation of converting the list to a set
        # means that the hrefs of the results of two different runners are excluded since
        # a set operation removes any duplicates
        # a_set = set(a)



        # uniq = []

        # for q in a:
        #          if q not in uniq:
        #             uniq.append(q)

        i+=1
        n+=1

    a = [j for j in results_list if not "fullReplay-profiles" in j]
    b = set([im for im in a if a.count(im) > 2])
    return b
    # d = Counter(a)
    # gres = [k for k,v in d.items() if v > 1]
    # return gres

# lst = [4,3,2,4,5,6,4,7,6,8]
# d =  Counter(lst)  # -> Counter({4: 3, 6: 2, 3: 1, 2: 1, 5: 1, 7: 1, 8: 1})
# res = [k for k, v in d.items() if v > 1]
# print(res)
# [4, 6]
def list_duplicates(seq):
    seen = set()
    seen_add = seen.add
    seen_twice = set(k for k in seq if k in seen or seen_add(k))
    return list(seen_twice)

























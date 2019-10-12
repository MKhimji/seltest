from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys

chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)

browser.get('https://www.racingpost.com/racecards/107/york/2019-10-12/739869')

window_before = browser.window_handles[0]
print(window_before)

elements = browser.find_elements_by_xpath("//a[contains(@class, 'RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')]")
runners = []

def find_profile_hrefs():
    for el in elements:
        x=el.get_attribute("href")
        runners.append(x)
        browser.execute_script("window.open()")
    a=len(runners)
    i=1
    n=0
    results_list=[]
    while i <= a:
        browser.switch_to.window(browser.window_handles[i])
        browser.get(runners[n])
        results = browser.find_elements_by_xpath("//a[contains(@href, '/results/')]")

        for res in results:
            x=res.get_attribute("href")
            results_list.append(x)
            results_set=set(results_list)
    i+=1
    n+=1
    print(results_set)
    print(browser.window_handles)
#i am not clicking on a link anymore but opening mutiple windows at once

# for runner in runners:
#     browser.execute_script('window.open("{}", "_blank");'.format(runner))
# for handle in browser.window_handles:
#     browser.switch_to.window(browser.window_handles[1])


# results = browser.find_elements_by_xpath("//a[contains(@href, '/results/')]")
# results_list=[]
# for res in results:
#     x=res.get_attribute("href")
#     results_list.append(x)
#     results_set=set(results_list)
#     print(results_set)
# elements[0].send_keys(Keys.ENTER)





# window_after = browser.window_handles[1]
# browser.switch_to_window(window_after)

# print(window_after)
# print(browser.current_url)


# window_before_2 = browser.window_handles[1]
# print(window_before_2)
# test = browser.find_element_by_css_selector('body > main > div > section:nth-child(3) > section:nth-child(2) > div:nth-child(2) > table > tbody > tr:nth-child(1) > td:nth-child(1) > div > a:nth-child(2)').send_keys(Keys.ENTER)
# window_after_2 = browser.window_handles[2]
# browser.switch_to_window(window_after_2)

# print(window_after_2)
# print(browser.current_url)


















# def n1():
#     set_of_h = []
#     for i in elements:
#         j=i.get_attribute("text")
#         k = elements[0].get_attribute("href")
#         .click()
#         set_of_h.append(j)
#         print(k.current_url)
#     return set_of_h

# n=0
# s=set_of_h[n]
# ActionChains(browser).click(elements[0])








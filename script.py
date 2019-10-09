from selenium import webdriver
from selenium.webdriver import ActionChains

from selenium.webdriver.common.keys import Keys
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)




browser.get('https://www.racingpost.com/racecards/1353/newcastle-aw/2019-10-09/740104')
window_before = browser.window_handles[0]
print(window_before)
#test  is not specific enough its just going to find any of the runners.
# cant i say "go to rp home, find all element(s) by css_selector as below
runners = []
elements = browser.find_elements_by_xpath("//a[contains(@class, 'RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')]")

# for el in elements:
#     el.send_keys(Keys.COMMAND + 't')
def test():
    for el in elements:
        x=el.get_attribute("href")
        runners.append(x)
    return runners
# browser.execute_script("window.open('" + second_page +"');")

# for el in elements:
#     y=el.get_attribute("text")
#     runners.append(y)
# print(runners)


# results = browser.find_elements_by_xpath("//a[contains(@href, '/results/')]")
# results_list=[]
# for res in results:
#     x=res.get_attribute("href")
#     results_list.append(x)
#     results_set=set(results_list)
#     print(results_set)
# elements[0].send_keys(Keys.ENTER)

# for i in elements:
#     i.send_keys(Keys.COMMAND + 't')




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







# test2 = browser.find_element_by_class_name('v5-form-table')
# for i in test2:
#     a=i.get_attribute('load')
#     print(a)

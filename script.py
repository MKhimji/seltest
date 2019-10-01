from selenium import webdriver
from selenium.webdriver import ActionChains

from selenium.webdriver.common.keys import Keys
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)




browser.get('https://www.racingpost.com/racecards/1079/kempton-aw/2019-10-01/739097')
# window_before = browser.window_handles[0]
# print(window_before)
# test is not specific enough its just going to find any of the runners.
# cant i say "go to rp home, find all element(s) by css_selector as below
#
# name_col = browser.find_elements_by_css_selector('body > div.ui-canvas.js-contentWrapper.ui-advertising__skinsWrp.ui-advertising__skinsWrp_secNav > div > main > section > div.RC-runnerRowWrapper.js-RC-runnerRowWrapper > div:nth-child(1) > div.RC-runnerCardWrapper > div.RC-runnerRowHorseWrapper > div.RC-runnerMainWrapper > a > RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')

elements = browser.find_elements_by_xpath("//a[contains(@class, 'RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')]")
# name_col = browser.find_elements_by_class_name('RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')


# name_col = browser.find_elements_by_css_selector('body > div.ui-canvas.js-contentWrapper.ui-advertising__skinsWrp.ui-advertising__skinsWrp_secNav > div > main > section > div.RC-runnerRowWrapper.js-RC-runnerRowWrapper > div:nth-child(1)')
# name_col = browser.find_elements_by_css_selector('body > div.ui-canvas.js-contentWrapper.ui-advertising__skinsWrp.ui-advertising__skinsWrp_secNav > div > main > section > div.RC-runnerRowWrapper.js-RC-runnerRowWrapper > div:nth-child(2) > div.RC-runnerCardWrapper > div.RC-runnerRowHorseWrapper > div.RC-runnerMainWrapper')

# name_col = browser.find_elements_by_class_name('RC-runnerMainWrapper')

for i in elements:
    x=i.get_attribute("text")
    print(x)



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

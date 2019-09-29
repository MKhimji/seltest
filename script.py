from selenium import webdriver
from selenium.webdriver import ActionChains

from selenium.webdriver.common.keys import Keys
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)



browser.get('https://www.racingpost.com/racecards/5/bath/2019-09-30/738857')

window_before = browser.window_handles[0]
print(window_before)
test = browser.find_element_by_css_selector('body > div.ui-canvas.js-contentWrapper.ui-advertising__skinsWrp.ui-advertising__skinsWrp_secNav > div > main > section > div.RC-runnerRowWrapper.js-RC-runnerRowWrapper > div:nth-child(1) > div.RC-runnerCardWrapper > div.RC-runnerRowHorseWrapper > div.RC-runnerMainWrapper > a').send_keys(Keys.ENTER)


window_after = browser.window_handles[1]
browser.switch_to_window(window_after)

print(window_after)
print(browser.current_url)
# for i in elements:
#     print(elements)
# test5 = browser.find_element_by_css_selector('body > main > div > section:nth-child(3) > section:nth-child(2) > div:nth-child(2) > table > tbody > tr:nth-child(1) > td:nth-child(1) > div > a:nth-child(2)')
# actions = ActionChains(browser)
# actions.move_to_element(test)
# window_before = browser.window_handles[0]
# actions.click()
# window_after = browser.window_handles[1]
# browser.switch_to_window(window_after)
# # actions.move_to_element(test5)
# actions.perform()
# print(browser.current_url)



#works

# test = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm > strong > a')
# a=test.get_attribute("text")
# print(a)






#works
# test3 = browser.find_element_by_css_selector('#tab-1')

#doesnt work even tab > table etc
#doesnt work cant access the first row even inside the table
#test5 = browser.find_element_by_xpath('//table')
#test2 = browser.find_element_by_xpath('//table/tbody/tr[1]')

#test2 = browser.find_element_by_class_name('v5-form-table')
#test4 = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm > strong > a')









test2 = browser.find_elements_by_class_name("v5-list-dtlhdr")
for i in test2:
     print(i.text)


# -----------------------------------------#


# a=test.get_attribute("href")
# print(a)
# ActionChains(browser).move_to_element(test).click(element).perform()


#----------------------------------------#

# elements = browser.find_elements_by_xpath("//a[contains(@load, 'file:/racing/racecard/horse/')]")
# a=ActionChains(browser).click(elements[0]).perform()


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




# print(browser.current_url)



# test2 = browser.find_element_by_class_name('v5-form-table')
# for i in test2:
#     a=i.get_attribute('load')
#     print(a)

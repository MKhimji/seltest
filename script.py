from selenium import webdriver
from selenium.webdriver import ActionChains

chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)

# browser.get('https://www.skysports.com/racing/racecards/beverley/18-09-2019/908000/westwood-handicap')
# test = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm > strong > a')
# a=test.get_attribute("text")
# print(a)




browser.get('https://www.skysports.com/racing/racecards/lingfield-park/24-09-2019/908843/sky-sports-racing-on-sky-415-handicap')

# test = browser.find_element_by_css_selector('#overlay-1 > h3 > a')

# test3 = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm > strong > a')
# test2 = browser.find_element_by_xpath("//a[contains(@href, '/racing/form-profiles/horse/1024956/mardle')]")
test4 = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm')
test5 = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm > strong > a')

test6 = browser.find_element_by_xpath("//a[contains(@href, '/racing/form-profiles/horse/')]")

# ActionChains(browser).move_to_element(test4).click(test5).click(test6).perform()

#-----#

actions = ActionChains(browser)
actions.move_to_element(test4)
actions.click(test5)
actions.click(test6)
actions.perform()


# test7 = browser.find_element_by_css_selector('body > div.v5-wrap > div.v5-content > div > div.col2 > div > div > div.v5-list-dtlhdr > ul > li:nth-child(1) > h3')

# test7 = browser.find_element_by_css_selector('body > div.v5-wrap > div.v5-content > div > div.col2 > div > div > div.v5-table-filter > h3')

# test7 = browser.find_element_by_xpath('/html/body/div[1]/div[4]/div/div[2]/div/div/div[1]/ul/li[1]/h3')
# ActionChains(browser).move_to_element(test7)

# test2 = browser.find_elements_by_class_name("v5-list-dtlhdr")
# for i in test2:
#     print(i.text)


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

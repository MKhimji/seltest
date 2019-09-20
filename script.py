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



browser.get('https://www.skysports.com/racing/racecards/ayr/20-09-2019/908353/h-v-commissioning-services-ltd-handicap')

test = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm > strong > a')
a = test.text
test2 = browser.find_element_by_link_text("a")
print(test2)
# ActionChains(browser).move_to_element(test).click(test2).perform()


test3 = browser.find_element_by_xpath('/html/body/div[1]/div[4]/div/div[2]/div/div/h3')
print(test3.text)
# a=test.get_attribute("href")
# print(a)
# test2 = browser.find_element_by_xpath('//*[@id="overlay-1"]/ul/li/a')
# ActionChains(browser).move_to_element(test).click(element).perform()
# elements = browser.find_elements_by_xpath("//a[contains(@href, '/racing/form-profiles/horse/')]")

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


    # test3 = browser.find_element_by_css_selector('overlay-1-next > ul > li > a')
# ActionChains(browser).click(test2).perform()
# ActionChains(browser).move_to_element(test).click()
# testx = browser.find_element_by_class_name('v5-hdr-t3')
# print(test3.text)


# ActionChains(browser).click(test)
# print(browser.current_url)



# test2 = browser.find_element_by_class_name('v5-form-table')
# for i in test2:
#     a=i.get_attribute('load')
#     print(a)

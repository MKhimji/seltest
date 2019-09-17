from selenium import webdriver

chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)
browser.get('https://www.skysports.com/racing/racecards/redcar/17-09-2019/907845/racing-tv-straight-mile-series-handicap')

test = browser.find_element_by_css_selector('#row-1 > td.tbl-td-nm > strong > a')
a=test.get_attribute("text")
print(a)


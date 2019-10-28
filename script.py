import re
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from itertools import islice
chrome_options = webdriver.ChromeOptions()
chrome_options.add_argument('--headless')
chrome_options.add_argument('--no-sandbox')
chrome_options.add_argument('--disable-dev-shm-usage')

browser = webdriver.Chrome(chrome_options=chrome_options)
url = 'https://www.racingpost.com'
browser.get(url)
window_before = browser.window_handles[0]
f= open("results.txt","w+")
def racecards_list():
    # Append to href_list the list of hrefs of all racecards
    racecards = browser.find_elements_by_xpath("//a[contains(@href, '/racecards/')]")
    href_list = []
    # find '/racecards/2019-10-18/some 6-9 digit number'
    for racecard in racecards:
          href = racecard.get_attribute("href")
          match = re.search(r'\d{4}-\d{2}-\d{2}/\d{6,9}', href)
          match2 = re.search('galway', href)
          match3 = re.search('sha-tin', href)
          match4 = re.search('kyoto', href)
          match5 = re.search('longchamp', href)
          match6 = re.search('hanover', href)
          match7 = re.search('wexford', href)
          if match and not match2 and not match3 and not match4 and not match5 and not match6 and not match7:
              href_list.append(href)
    for hr in href_list:
          browser.execute_script("window.open()")
    no_of_racecards=len(href_list)
    total_racecard_windows=len(browser.window_handles)
    print("No of racecards:", no_of_racecards)
    print("No of windows:", total_racecard_windows)
    i=1
    n=0
    while i <= no_of_racecards:
        browser.switch_to.window(browser.window_handles[i])
        print("Switching to window:", i)
        browser.get(href_list[n])
        print(browser.current_url)
        elements = browser.find_elements_by_xpath("//a[contains(@class, 'RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')]")
        racecard_time = browser.find_element_by_css_selector("body > div.ui-canvas.js-contentWrapper.ui-advertising__skinsWrp.ui-advertising__skinsWrp_secNav > div > main > section > div.RC-cardHeader > div.RC-cardHeader__courseInfo > div.RC-courseHeader > div.RC-courseHeader__timeHolder > span")
        print(racecard_time.text)
        runners_profile_hrefs = []
        for el in elements:
            profile=el.get_attribute("href")
            runners_profile_hrefs.append(profile)
        no_of_runners=len(runners_profile_hrefs)
        print("No of runners:", no_of_runners)

        # Append to results_list the results from each profile
        results_list=[]

        c=1
        e=0
        while c <= no_of_runners:
            browser.find_element_by_css_selector("body").send_keys(Keys.CONTROL + 't')
            no_of_windows = len(browser.window_handles)
            browser.switch_to.window(browser.window_handles[no_of_windows-1])
            browser.get(runners_profile_hrefs[e])
            print(browser.current_url)
            results = browser.find_elements_by_xpath("//a[contains(@href, '/results/')]")
            for res in results:
                result_href=res.get_attribute("href")
                # match10 = re.match('https://www.racingpost.com/results/', result_href)
                # if not match10:
                results_list.append(result_href)
            browser.find_element_by_css_selector("body").send_keys(Keys.CONTROL + 'w')
            c+=1
            e+=1
            results_list_without_string = [j for j in results_list if not "fullReplay-profiles" in j]

            b = set([x for x in results_list_without_string if results_list_without_string.count(x) > 2])
            for duplicate in b:
                f.write(duplicate + '\n')
        i+=1
        n+=1
        # yield results_list_without_string
        # b = set([x for x in results_list_without_string if results_list_without_string.count(x) > 2])
    yield b
# si = iter(b)
# return next(islice(b,4))




    #results_list_without_string = [j for j in results_list if not "fullReplay-profiles" in j]

# browser.get('https://www.racingpost.com/racecards/513/wolverhampton-aw/2019-10-18/742635')
# window_before = browser.window_handles[0]

# elements = browser.find_elements_by_xpath("//a[contains(@class, 'RC-runnerName ui-link ui-link_marked js-popupLink js-bestOddsRunnerHorseName')]")
# runners_profile_hrefs = []
# def find_profile_hrefs():
#     for el in elements:
#         profile=el.get_attribute("href")
#         runners_profile_hrefs.append(profile)
#         browser.execute_script("window.open()")
#     no_of_runners=len(runners_profile_hrefs)
#     print("No of runners:", no_of_runners)
#     i=1
#     n=0
#     # Append to results_list the results from each profile
#     results_list=[]
#     while i <= no_of_runners:
#         browser.switch_to.window(browser.window_handles[i])
#         browser.get(runners_profile_hrefs[n])
#         results = browser.find_elements_by_xpath("//a[contains(@href, '/results/')]")

#         for res in results:
#             result_href=res.get_attribute("href")
#             results_list.append(result_href)
#         i+=1
#         n+=1
#     results_list_without_string = [j for j in results_list if not "fullReplay-profiles" in j]

#     # 2 links to same result on each runner profile
#     # Need create a list from results_list_without_string of all
#     # links which have a count of greater than
#     # than 2 since if there are 3 links to the same result
#     # it means that 2 runners have participated in the same race
#     b = set([x for x in results_list_without_string if results_list_without_string.count(x) > 2])
#     f= open("results.txt","w+")
#     for duplicate in b:
#         f.write(duplicate + '\n')
#     return b























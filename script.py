"""
Web scraping rp.com.

"""

import re
from itertools import permutations, combinations
from selenium import webdriver
from selenium.webdriver.common.keys import Keys

CHROME_OPTIONS = webdriver.ChromeOptions()
CHROME_OPTIONS.add_argument('--headless')
CHROME_OPTIONS.add_argument('--no-sandbox')
CHROME_OPTIONS.add_argument('--disable-dev-shm-usage')

F = open("results.txt", "w+")
# find runners which have competed in the same race

def find_common_hrefs_between_runners():
    browser = webdriver.Chrome(options=CHROME_OPTIONS)
    url = 'https://www.racingpost.com'
    browser.get(url)
    # Append to href_list the list of hrefs of all racecards
    racecards = browser.find_elements_by_xpath(
        "//a[contains(@href, '/racecards/')]"
        )
    href_list = []
    # Find and append '/racecards/2019-10-18/some 6-9 digit number'
    for racecard in racecards:
        href = racecard.get_attribute("href")
        # Filter hrefs by regex to omit racecards of the form
        # '/racecards/next-race/
        string = re.search(r'\d{4}-\d{2}-\d{2}/\d{6,9}', href)
        if string:
            with open('course_list.txt', 'r') as course_list:
                course = href.split("/")[5]
                contents = course_list.read()
                if course in contents:
                    href_list.append(href)
    for href in href_list:
        browser.execute_script("window.open()")
    no_of_racecards = len(href_list)
    # total_racecard_windows = len(browser.window_handles)
    # print("No of racecards:", no_of_racecards)
    # print("No of windows:", total_racecard_windows)
    i = 1
    n = 0

    while i <= no_of_racecards:
        browser.switch_to.window(browser.window_handles[i])
        # print("Switching to window:", i)
        browser.get(href_list[n])
        # print(browser.current_url)
        runner_names = browser.find_elements_by_xpath(
            "//a[contains(@class, "
            "'RC-runnerName ui-link ui-link_marked js-popupLink "
            "js-bestOddsRunnerHorseName' "
            ")]"
        )
        racecard_time = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav"
            "> div > main > section > div.RC-cardHeader"
            "> div.RC-cardHeader__courseInfo > div.RC-courseHeader"
            "> div.RC-courseHeader__timeHolder > span"
        )
        venue = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav"
            "> div > main > section > div.RC-cardHeader"
            "> div.RC-cardHeader__courseInfo > div.RC-courseHeader"
            "> div.RC-courseHeader__mainContentHolder > a > h1"
        )
        # print(venue.text)
        # print(racecard_time.text)

        F.write('{} {}'.format(venue.text, racecard_time.text))
        F.write("\n")
        runners_profile_hrefs = []
        for runner_name in runner_names:
            profile = runner_name.get_attribute("href")
            runners_profile_hrefs.append(profile)
        no_of_runners = len(runners_profile_hrefs)
        # print("No of runners:", no_of_runners)

        # Append to results_list the results from each profile
        results_list = []

        c = 1
        e = 0
        # Get the profile of each runner in a new tab
        # Collect and filter their results
        while c <= no_of_runners:
            browser.find_element_by_css_selector(
                "body").send_keys(Keys.CONTROL + 't')
            no_of_windows = len(browser.window_handles)
            browser.switch_to.window(browser.window_handles[no_of_windows - 1])
            browser.get(runners_profile_hrefs[e])
            # print(browser.current_url)
            results = browser.find_elements_by_xpath(
                "//a[contains(@href, '/results/')]")
            for res in results:
                result_href = res.get_attribute("href")
                results_list.append(result_href)
            browser.find_element_by_css_selector(
                "body").send_keys(Keys.CONTROL + 'w')
            c += 1
            e += 1
            # Filter out '/racingpost.com/results/'
            results_list_without_string = [
                j for j in results_list
                if "fullReplay-profiles" not in j
                if len(j) > 35
                ]
            # Min of 2 links to same result on one runner profile
            # So if there is 3 or more that means two or more runners
            # have common result hrefs
            common_hrefs = [
                x for x in results_list_without_string
                if results_list_without_string.count(x) > 2
                ]

        i += 1
        n += 1
        # common_hrefs still produces duplicates
        set_common_hrefs = set(common_hrefs)
        for duplicate in set_common_hrefs:
            F.write(duplicate + '\n')
    F.close()
    yield set_common_hrefs


# find runners in any profile which have runners in common with
# current runne
def find_distances_between_common_runners():
    browser = webdriver.Chrome(options=CHROME_OPTIONS)
    url = 'https://www.racingpost.com'
    browser.get(url)
    # Append to href_list the list of hrefs of all racecards
    racecards = browser.find_elements_by_xpath(
        "//a[contains(@href, '/racecards/')]"
        )
    racecard_href_list = []
    # Find and append '/racecards/2019-10-18/some 6-9 digit number'
    for racecard in racecards:
        racecard_href = racecard.get_attribute("href")
        # Filter hrefs by regex to omit racecards of the form
        # '/racecards/next-race/
        string = re.search(r'\d{4}-\d{2}-\d{2}/\d{6,9}', racecard_href)
        if string:
            with open('course_list.txt', 'r') as course_list:
                course = racecard_href.split("/")[5]
                contents = course_list.read()
                if course in contents:
                    racecard_href_list.append(racecard_href)
    for racecard_href in racecard_href_list:
        browser.execute_script("window.open()")
    no_of_racecards = len(racecard_href_list)
    # total_racecard_windows = len(browser.window_handles)
    # print("No of racecards:", no_of_racecards)
    # print("No of windows:", total_racecard_windows)
    i = 1
    n = 0

    while i <= no_of_racecards:
        browser.switch_to.window(browser.window_handles[i])
        # print("Switching to window:", i)
        browser.get(racecard_href_list[n])
        # print(browser.current_url)
        runner_names = browser.find_elements_by_xpath(
            "//a[contains(@class, "
            "'RC-runnerName ui-link ui-link_marked js-popupLink "
            "js-bestOddsRunnerHorseName' "
            ")]"
        )
        racecard_time = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav"
            "> div > main > section > div.RC-cardHeader"
            "> div.RC-cardHeader__courseInfo > div.RC-courseHeader"
            "> div.RC-courseHeader__timeHolder > span"
        )
        venue = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav"
            "> div > main > section > div.RC-cardHeader"
            "> div.RC-cardHeader__courseInfo > div.RC-courseHeader"
            "> div.RC-courseHeader__mainContentHolder > a > h1"
        )
        # print(venue.text)
        # print(racecard_time.text)

        F.write('{} {}'.format(venue.text, racecard_time.text))
        F.write("\n")
        runners_profile_hrefs = []
        profile_names = []
        for runner_name in runner_names:
            profile = runner_name.get_attribute("href")
            profile_name = runner_name.text
            runners_profile_hrefs.append(profile)
            profile_names.append(profile_name)
        no_of_runners = len(runners_profile_hrefs)
        print("No of runners:", no_of_runners)

        # Append to results_list the results from each profile
        results_list = []
        runner_counter = 0
        c = 1
        e = 0
        # Get the profile of each runner in a new tab
        # Collect and filter their results
        # Close the tab
        while c <= no_of_runners:
            browser.find_element_by_css_selector(
                "body").send_keys(Keys.CONTROL + 't')
            no_of_windows = len(browser.window_handles)
            browser.switch_to.window(browser.window_handles[no_of_windows - 1])
            browser.get(runners_profile_hrefs[e])
            # print(browser.current_url)
            results = browser.find_elements_by_xpath(
                "//a[contains(@href, '/results/')]")
            for res in results:
                # browser.execute_script("window.open()")
                result_href = res.get_attribute("href")
                results_list.append(result_href)
                results_list_without_string = [
                    j for j in results_list
                    if "fullReplay-profiles" not in j
                    if len(j) > 35
                    ]
            browser.find_element_by_css_selector(
                "body").send_keys(Keys.CONTROL + 'w')

            counter = 1
            counter_e = 0
            while counter <= len(results_list_without_string):
                browser.find_element_by_css_selector(
                    "body").send_keys(Keys.CONTROL + 't')
                no_of_windows = len(browser.window_handles)
                browser.switch_to.window(browser.window_handles[no_of_windows - 1])
                browser.get(results_list_without_string[counter_e])
                # print(browser.current_url)
                runners_in_results_href = browser.find_elements_by_xpath(
                    "//a[contains(@class, 'rp-horseTable__horse__name')]"
                    )
                distance_beaten = browser.find_elements_by_xpath(
                    "//span[contains(@class, 'rp-horseTable__pos__length')]"
                    )

                browser.find_element_by_css_selector(
                    "body").send_keys(Keys.CONTROL + 'w')
                result_runners = []
                distances_beaten = []
                for runner in runners_in_results_href:
                    result_runners.append(runner.text)
                for distance in distance_beaten:
                    distances_beaten.append(distance.text)
                d = 0
                while d <= len(result_runners) - 1:
                    new_list = [profile_names[runner_counter]
                                + result_runners[d]
                                + distances_beaten[d]]

                    d += 1
                    yield new_list
                runner_counter += 1
                counter += 1
                counter_e += 1
            c += 1
            e += 1
            # Filter out '/racingpost.com/results/'
            # results_list_without_string = [
            #     j for j in results_list
            #     if "fullReplay-profiles" not in j
            #     if len(j) > 35
            #     ]
            # Min of 2 links to same result on one runner profile
            # So if there is 3 or more that means two or more runners
            # have common result hrefs
            # common_hrefs = [
            #     x for x in results_list_without_string
            #     if results_list_without_string.count(x) > 2
            #     ]
        i += 1
        n += 1
        # common_hrefs still produces duplicates
        # set_common_hrefs = set(common_hrefs)
        # for duplicate in set_common_hrefs:
        # F.write(duplicate + '\n')
    F.close()
    yield new_list

"""
Web scraping rp.com.

"""

import re
import psycopg2
from fractions import Fraction
from unidecode import unidecode
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from collections import deque
options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')

F = open("results.txt", "w+")
# find runners which have competed in the same race

def find_common_hrefs_between_runners():
    browser = webdriver.Chrome(options=options)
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
        # Get the profile of each runner inew tab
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


# def cut_first_n_characters(string, n):
    # return string[:n]

# find runners in any profile which have runners in common with
# current runne
def connect_to_db():
    
    con = psycopg2.connect("dbname=horse user=muhammad password='huntern1'")
    cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS distances")
    sql = '''CREATE TABLE DISTANCES(
        id SERIAL PRIMARY KEY, 
        event_date DATE, 
        runner_1 VARCHAR(50), 
        runner_2 VARCHAR(50), 
        distance_beaten REAL,
        event_distance REAL,
        event_details VARCHAR(30) 
        going VARCHAR(10)
)'''
    cur.execute(sql)

def scale_mile_furlong(distance):
    """
    3m1f to 3.1, 6f to 0.6, 71/2f to 0.75(Lingfield turf) 
    3m21/2f to 3.25 

    """
    format_distance = str(distance).replace("f", "").replace("m", ".").strip()

    if len(format_distance) == 1:
        scale_distance = float(format_distance)/10
    if len(format_distance) >= 3:
 # unidecode for distances with fractions, e.g. 3m41/2 furlong
 # allows us to turn the 1/2 from racecard_distance_text(as unicode)
 # into 1/2 (ascii) so we can then convert it to float
        unicode_to_ascii = unidecode(format_distance).split()
        if len(unicode_to_ascii) == 1:
            scale_distance = float(unicode_to_ascii[0])
        elif unicode_to_ascii[1] == '1/2':
            scale_distance = round(float(unicode_to_ascii[0]) + 0.05, 2)
        elif unicode_to_ascii[1] == '1/4':
            scale_distance = round(float(unicode_to_ascii[0]) + 0.25, 2)
    if len(format_distance) == 2:
        if (distance == '1m') or (distance == '2m') or \
           (distance == '3m') or (distance == '4m'):
            scale_distance = float(format_distance)
        else:
            # for 7 1/2f lingfield and others of this form
            unicode_to_ascii = float(sum(Fraction(y) for y in unidecode(format_distance).split()))
            scale_distance = unicode_to_ascii/10
    return scale_distance


def find_distances_between_common_runners():
    browser = webdriver.Chrome(options=options)
    try:
        url = 'https://www.racingpost.com'
    except StaleElementReferenceException:
        url = 'https://www.racingpost.com/racecards/tomorrow'
    finally:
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
                #racecard_href.split("/")[5] is the course name
                course = racecard_href.split("/")[5]
                contents = course_list.read()
                if course in contents:
                    racecard_href_list.append(racecard_href)
    # Need to try go one racecard at a time instead of opening up
    # all the tabs at once
    # if not rc[i]: where rc[i] is i'th element of racecard href 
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
            "'RC-runnerName ui-link ui-link_table js-popupLink "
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
        age_bracket = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav"
            "> div > main > section > div.RC-cardHeader"
            "> div.RC-cardHeader__courseDetails.RC-cardHeader__course"
            "Details--desktop > span:nth-child(4)"
        )
        racecard_distance = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav"
            "> div > main > section > div.RC-cardHeader"
            "> div.RC-cardHeader__courseDetails.RC-cardHeader__course"
            "Details--desktop > strong"
        )
        race_description = browser.find_element_by_css_selector(
            "body > div.ui-canvas.js-contentWrapper.ui-advert"
            "ising__skinsWrp.ui-advertising__skinsWrp_secNav" 
            "> div > main > section > div.RC-cardHeader" 
            "> div.RC-cardHeader__courseDetails.RC-cardHeader__course"
            "Details--desktop"
            ) 
        
        novice = re.search("Novice", race_description.text)
        novices = re.search("Novices'", race_description.text)
        maidens = re.search("Maiden", race_description.text)
        juveniles = re.search("Juvenile", race_description.text)
        nh_flat = ["National Hunt Flat Race"]
        if nh_flat[0] not in race_description.text:
            if not (novice or novices or maidens or juveniles):
                # print(race_description.text)
                # print(venue.text)
                # print(racecard_time.text)
                # print(age_bracket.text)
                racecard_distance_text = racecard_distance.text
                # print(racecard_distance_text)
                yield scale_mile_furlong(racecard_distance_text)

                if age_bracket.text[1:4] != '3yo' or age_bracket.text[1] != 2:
                    F.write('{} {}'.format(venue.text, racecard_time.text))
                    F.write("\n")
                    runners_profile_hrefs = []
                    profile_names = []
                    for runner_name in runner_names:
                        profile = runner_name.get_attribute("href")
                        profile_name = runner_name.text
                        runners_profile_hrefs.append(profile)
                        profile_names.append(profile_name)
                        # con = psycopg2.connect("dbname= user=m password=''")
                        # cur = con.cursor()
                        # cur.execute("SELECT * FROM DISTANCES WHERE event_distance <= 3 and event_distance >= 2.5")
                    # print(profile_names)
                    no_of_runners = len(runners_profile_hrefs)
                    # print("No of runners:", no_of_runners)

                    c = 1
                    e = 0
                    racecard_runner_counter = 0

                    # Get the profile of each runner in a new tab
                    # Collect and filter their results
                    # Close the tab

                    while c <= no_of_runners:
                        browser.find_element_by_css_selector(
                            "body").send_keys(Keys.CONTROL + 't')
                        no_of_windows = len(browser.window_handles)
                        browser.switch_to.window(browser.window_handles[no_of_windows - 1])
                        browser.get(runners_profile_hrefs[e])
                        form_table = WebDriverWait(browser, 10).until(lambda x: x.find_element_by_xpath(
                            "//table[contains(@class, "
                            "'ui-table hp-formTable ui-table_type1' "
                            ")]"
                            ))
                        form_line_list = []

                        for row in form_table.find_elements_by_xpath(
                                ".//tr[@class='ui-table__row']"
                            ):
                            form_line = ([td.text for td in row.find_elements_by_xpath(
                                ".//td[@class='ui-table__cell']"
                                )])
                            form_line_slice = form_line[1:4]
                            for form_line in form_line_slice:
                                form_line_slice[1] = scale_mile_furlong(form_line_slice[1])
                            form_line_slice_tuple = tuple(form_line_slice)
                            if form_line_slice_tuple:
                                form_line_list.append(form_line_slice_tuple)

                        yield form_line_list
                        # print(browser.current_url)

                        results = browser.find_elements_by_xpath(
                            "//a[contains(@href, '/results/')]")

                        # Loop through one runner at a time
                        # appending the urls of the results of
                        # that runner to results_list

                        results_list = []

                        # on one racecard

                        distances_between_each_runner = []
                        finishing_positions = []
                        final_finishing_positions = []
                        finishing_position = browser.find_elements_by_xpath(
                            "//span[contains(@class, 'false')]"
                        )
                        for pos in finishing_position:
                            finishing_positions.append(pos.text)
                        for pos_text in finishing_positions:
                            pos_text_final = pos_text.split("/")[0]
                            final_finishing_positions.append(pos_text_final)
                        for res in results:
                            result_href = res.get_attribute("href")
                            results_list.append(result_href)
                            results_list_without_string = [
                                j for j in results_list
                                if "fullReplay-profiles" not in j
                                if len(j) > 35
                            ]
                        seen = set()
                        unique_results = [x for x in results_list_without_string
                                          if not (x in seen or seen.add(x))]
                        href_and_pos = zip(unique_results, final_finishing_positions)
                        href_and_pos_list = list(href_and_pos)
                        href_and_pos_list_final = [
                            i for i in href_and_pos_list
                            if i[1] != 'PU'\
                            if i[1] != 'F'\
                            if i[1] != 'SU'\
                            if i[1] != 'UR' \
                            if i[1] != 'DSQ' \
                            if i[1] != 'RO' \
                            if i[1] != 'BD' \
                            if i[1] != 'RR'\
                            if i[1] != 'REF'
                        ]
                        yield href_and_pos_list_final
                        browser.find_element_by_css_selector(
                            "body").send_keys(Keys.CONTROL + 'w')
                        form_counter = 0
                        counter = 1
                        counter_1 = 0
                        href_and_pos_counter = 0
                        while counter <= len(href_and_pos_list_final):
                            browser.find_element_by_css_selector(
                                "body").send_keys(Keys.CONTROL + 't')
                            no_of_windows = len(browser.window_handles)
                            browser.switch_to.window(
                                browser.window_handles[no_of_windows - 1]
                                )

                            browser.get(href_and_pos_list_final[counter_1][0])
                            href_and_pos_tuple = (href_and_pos_list_final[href_and_pos_counter])
                            href_and_pos_tuple_list = list(href_and_pos_tuple)
                            yield href_and_pos_tuple_list

                            extract_date_from_result_href = browser.current_url.split("/")[6]
                            yield extract_date_from_result_href
                            runners_in_results_href = browser.find_elements_by_xpath(
                                "//a[contains(@class, 'rp-horseTable__horse__name')]"
                                )
                            distance_beaten = browser.find_elements_by_xpath(
                                "//span[contains(@class, 'rp-horseTable__pos__length')]"
                                )
                            result_runners = []
                            distances_beaten = []
                            final_distances_beaten = []
                            final_distances_beaten_decimal = []
                            for runner in runners_in_results_href:
                                if ((runner.text).rsplit(" ", 1)[0] != \
                                    profile_names[racecard_runner_counter]):
                                    result_runners.append((runner.text).rsplit(" ", 1)[0])
                            # print(result_runners)
                            for distance in distance_beaten:
                                distances_beaten.append(distance.text)
                            for final_distance in distances_beaten:
                                final_isolated_distance = final_distance.split("[")[0]
                                final_isolated_distance_no_whitespace = \
                                final_isolated_distance.strip()
                                final_distances_beaten.append(final_isolated_distance_no_whitespace)
                            final_distances_beaten[:] = [
                                '0' if x == 'nk' or\
                                       x == 'hd' or\
                                       x == 'sh' or\
                                       x == 'nse' or\
                                       x == 'shd' or\
                                       x == 'dist' or\
                                       x == 'dht' or\
                                       x == 'snk' else
                                x for x in final_distances_beaten
                            ]

                            yield final_distances_beaten[:][1:]
                            for f_d_b in final_distances_beaten[:][1:]:
                                final_distance_decimal = float(sum(
                                    Fraction(y) for y in unidecode(f_d_b).split()
                                    ))
                                final_distances_beaten_decimal.append(final_distance_decimal)
                            yield final_distances_beaten_decimal


                            browser.find_element_by_css_selector(
                                "body").send_keys(Keys.CONTROL + 'w')
                            d = 0
                            z = 0
                            r = int(href_and_pos_tuple_list[1]) - 1
                            while d <= len(result_runners) - 1:
                                # d = deque(form_line_list[nn][1], form_line_list[nn][2], form_line_list[nn][3])

                                if href_and_pos_tuple_list[1] == 1:
                                    qa = final_distances_beaten_decimal[1:]
                                    qa_sum = sum(qa)
                                    names_and_distance_between_runners_tuple = (
                                        extract_date_from_result_href,
                                        profile_names[racecard_runner_counter],
                                        result_runners[d],
                                        str(qa_sum),
                                        form_line_list[form_counter][1],
                                        form_line_list[form_counter][2],

                                        )
                                if href_and_pos_tuple_list != 1:
                                    if z < r:
                                        distances_up = final_distances_beaten_decimal[z:r]
                                        names_and_distance_between_runners_tuple = (
                                            extract_date_from_result_href,
                                            profile_names[racecard_runner_counter],
                                            result_runners[d],
                                            str(-sum(distances_up)),
                                            form_line_list[form_counter][1],
                                            form_line_list[form_counter][2],

                                            )
                                    if z == r:
                                        qa = final_distances_beaten_decimal[r]
                                        names_and_distance_between_runners_tuple = (
                                            extract_date_from_result_href,
                                            profile_names[racecard_runner_counter],
                                            result_runners[d],
                                            str(qa),
                                            form_line_list[form_counter][1],
                                            form_line_list[form_counter][2],
                                            )

                                    if z > r:
                                        distances_down = final_distances_beaten_decimal[r:z+1]
                                        names_and_distance_between_runners_tuple = (
                                            extract_date_from_result_href,
                                            profile_names[racecard_runner_counter],
                                            result_runners[d],
                                            str(sum(distances_down)),
                                            form_line_list[form_counter][1],
                                            form_line_list[form_counter][2],
                                            )
                                d += 1
                                z += 1
                                yield names_and_distance_between_runners_tuple
                             
                                distances_between_each_runner.extend(
                                    names_and_distance_between_runners_tuple
                                )
                            form_counter += 1
                            counter += 1
                            counter_1 += 1
                            href_and_pos_counter += 1
                        
                        racecard_runner_counter += 1
                        c += 1
                        e += 1
                        yield distances_between_each_runner
        i += 1
        n += 1
    F.close()

for item in find_distances_between_common_runners():
    print(item)

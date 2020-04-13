"""
Web scraping rp.com.

"""
import itertools
import re
import psycopg2
from fractions import Fraction
from unidecode import unidecode
from selenium import webdriver
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import StaleElementReferenceException
from selenium.common.exceptions import NoSuchElementException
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


def get_links():
    
    """
    Get all relevant racecards from rp.com
    
    """
   
    browser = webdriver.Chrome(options=options)
    url = 'https://www.racingpost.com/racecards/big-race-entries'
    browser.get(url)
    # wait = WebDriverWait(browser, 20)
    # element = wait.until(EC.element_to_be_clickable(
    #     (
    #         By.XPATH, '//*[@id="cardsMatrix"]/div[1]/div[2]/div[2]/div/a[1]'
    #     )
    #     ))

    all_racecards = browser.find_elements_by_xpath(
        "//a[contains(@href, '/racecards/')]"
        )
    all_racecards_list = [racecard.get_attribute("href") for racecard in all_racecards if re.search(r'\d{4}-\d{2}-\d{2}/\d{6,9}', racecard.get_attribute("href"))]
    browser.close()
    racecards = []
    t = 0
    while t < len(all_racecards_list):
        with open('course_list.txt', 'r') as course_list:
            course = all_racecards_list[t].split("/")[5]
            contents = course_list.read()
            if course in contents:
                racecards.append(all_racecards_list[t])
        t += 1
    yield racecards 

def process_links(racecards):
    
    """

    filter links to remove 2yo, 3yo NHFR etc
    yield the next step in process which is to get
    form profiles of invidivual runners

    """

    browser = webdriver.Chrome(options=options)
    for racecard_href in racecards:
        browser.get(racecard_href)
        runner_names = browser.find_elements_by_xpath(
            "//a[contains(@class, "
            "'RC-runnerName ui-link ui-link_table js-popupLink "
            "js-bestOddsRunnerHorseName' "
            ")]"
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
                if not (race_description.text[-5:] == '(3yo)' or race_description.text[-5:] == '(2yo)'):
                    # will need racecard_distance_text when deciding which records to return
                    racecard_distance_text = scale_mile_furlong(racecard_distance.text)
                    form_links = [runner_name.get_attribute("href")
                                  for runner_name in runner_names]
                    names_of_runners = [runner_name.text
                                        for runner_name in runner_names]
                    browser.close()
                    yield form_links
                    yield names_of_runners

# Following two functions extract data from form table :
# form lines_list = ['Asc C4NHF 5K', 1.75, 'GS'] 
# href_and_post_list_final = [[('https://someresult, 1], [('https://..., 3)],...]]
# where href is the result href and the number repr finishing position.

def get_rows_in_form_table(form_links):

    browser = webdriver.Chrome(options=options)
    for form_link in form_links:
        form_line_list = []
        browser.get(form_link)
        form_table = WebDriverWait(browser, 10).until(lambda x: x.find_element_by_xpath(
            "//table[contains(@class, "
            "'ui-table hp-formTable ui-table_type1' "
            ")]"
            ))

        for row in form_table.find_elements_by_xpath(
                ".//tr[@class='ui-table__row']"
            ):
            form_line = ([td.text for td in row.find_elements_by_xpath(
                ".//td[@class='ui-table__cell']"
                )])

            # Not getting date at this point on the form table even though it's available
            # Rather extract it when on the results page as it's already in the correct 
            # format for Postgres

            form_line_slice = form_line[1:4]
            for f_line in form_line_slice:
                form_line_slice[1] = scale_mile_furlong(form_line_slice[1])
            form_line_slice_tuple = tuple(form_line_slice)
            if form_line_slice_tuple:
                form_line_list.append(form_line_slice_tuple)
        yield form_line_list
    browser.close()




def get_result_hrefs_finishing_positions(form_links):

    browser = webdriver.Chrome(options=options)
    for form_link in form_links:
        browser.get(form_link)
        results = browser.find_elements_by_xpath(
            "//a[contains(@href, '/results/')]")
        results_list = []
        finishing_positions = browser.find_elements_by_xpath(
            "//span[contains(@class, 'false')]"
        )

        finishing_positions_2 = [pos.text.split("/")[0] for pos in finishing_positions]
        results_list = [res.get_attribute("href") for res in results]
        results_list_without_string = [
            j for j in results_list
            if "fullReplay-profiles" not in j
            if len(j) > 35
            ]
        seen = set()
        unique_results = [x for x in results_list_without_string
                          if not (x in seen or seen.add(x))]

        href_and_pos = zip(unique_results, finishing_positions_2)
        href_and_pos_list = list(href_and_pos)
        # Ensure href_and_pos_list is not empty before appending
        # as I was getting empty lists representing trainer change notification
        if href_and_pos_list:
            yield href_and_pos_list
    browser.close()



# Now on results page

def find_distances_between_runners(href_and_pos_list, names_of_runners):

    browser = webdriver.Chrome(options=options)
    j = 0
    while len(href_and_pos_list) > j:
        browser.get(href_and_pos_list[j][0])
        extract_date_from_result_href = browser.current_url.split("/")[6]
        yield extract_date_from_result_href
        #hrefpos is a tuple
        hrefpos = href_and_pos_list[j]
        yield hrefpos

        results_table = WebDriverWait(browser, 10).until(lambda x: x.find_element_by_xpath(
            "//table[contains(@class, "
            "'rp-horseTable__table ng-scope' "
            ")]"
            ))
        comments = []
        for row in results_table.find_elements_by_xpath(
                ".//tr[@class='rp-horseTable__commentRow']"
            ):
            comment = (
                [td.text for td in row.find_elements_by_xpath(
                    ".//td")]
                 )    
            comments.append(comment)
            

        runners_in_results_href = browser.find_elements_by_xpath(
            "//a[contains(@class, 'rp-horseTable__horse__name')]"
            )
        distance_beaten = browser.find_elements_by_xpath(
            "//span[contains(@class, 'rp-horseTable__pos__length')]"
            )

        # Need full_result_runners list so I can zip comments with runners
        # Can't do it with result_runners because it doesn't
        # contain 1 of the runners, so there will be one extra comment
        # compared to the number of runners in result_runners
        full_result_runners = []
        result_runners = []
        final_distances_beaten = []
        final_distances_beaten_decimal = []
        for runner in runners_in_results_href:
            full_result_runners.append((runner.text).rsplit(" ", 1)[0])
            # don't need the distance a runner was beaten by itself
            if ((runner.text).rsplit(" ", 1)[0] != \
                names_of_runners):
                result_runners.append((runner.text).rsplit(" ", 1)[0])
        runners_comments = list(zip(full_result_runners, comments))
        yield runners_comments
        # Need to yield result_runners for calculate_distances_between_runners
        yield result_runners
        
        distances_beaten = [distance.text for distance in distance_beaten]

        for final_distance in distances_beaten:
            final_isolated_distance = final_distance.split("[")[0]
            final_isolated_distance_no_whitespace = \
            final_isolated_distance.strip()
            final_distances_beaten.append(final_isolated_distance_no_whitespace)



        final_distances_beaten[:] = [('0' if x == 'nk' or x == 'hd' or x == 'sh' or x == 'nse' or x == 'shd' or x == 'dist' or x == 'dht' or x == 'snk' else ('5000' if x == '' else x)) for x in final_distances_beaten]


        for f_d_b in final_distances_beaten[:][1:]:
            final_distance_decimal = float(sum(
                Fraction(y) for y in unidecode(f_d_b).split()
                ))
            final_distances_beaten_decimal.append(final_distance_decimal)
        yield final_distances_beaten_decimal
        j += 1
    browser.close()

def calculate_distances_between_runners(extract_date_from_result_href, hrefpos, runners_comments, result_runners, names_of_runners, form_line_list, final_distances_beaten_decimal):

    """
    On result page find distances between runners and
    create row ready for database. 

    """
    distances = []
    d = 0
    z = 0 
    while d <= len(result_runners) - 1:
        cnt = len([i for i in final_distances_beaten_decimal if i < -5000])
        try:
            r = int(hrefpos[1]) - 1
        # deal with PU, UR, DSQ etc
        except ValueError:
            r = 5000
        # if the runner finished 1st
        
        if hrefpos[1] == 1:
            sum_of_distances = sum(final_distances_beaten_decimal[:z+1])
            names_and_distance_between_runners_tuple = (
                extract_date_from_result_href,
                names_of_runners,
                result_runners[d],
                str(sum_of_distances),
                form_line_list[1],
                form_line_list[2],
                runners_comments[0][1]
                )

        # if the runner did not finish first
        if hrefpos[1] != 1:
            if r == 5000:
                # cnt = len([i for i in final_distances_beaten_decimal if i < -1000])
                names_and_distance_between_runners_tuple = (
                    extract_date_from_result_href,
                    names_of_runners,
                    result_runners[d],
                    form_line_list[1],
                    form_line_list[2],
                    cnt,
                    runners_comments[cnt][1]
                    )
            if r != 5000:
                if z < r:
                    distances_up = final_distances_beaten_decimal[z:r]
                    names_and_distance_between_runners_tuple = (
                        extract_date_from_result_href,
                        names_of_runners,
                        result_runners[d],
                        str(-sum(distances_up)),
                        form_line_list[1],
                        form_line_list[2],
                        runners_comments[r][1]
                        )
                if z == r:
                    sum_of_distances = final_distances_beaten_decimal[r]
                    names_and_distance_between_runners_tuple = (
                        extract_date_from_result_href,
                        names_of_runners,
                        result_runners[d],
                        str(sum_of_distances),
                        form_line_list[1],
                        form_line_list[2],
                        runners_comments[r][1]
                        )

                if z > r:
                    distances_down = final_distances_beaten_decimal[r:z+1]
                    names_and_distance_between_runners_tuple = (
                        extract_date_from_result_href,
                        names_of_runners,
                        result_runners[d],
                        str(sum(distances_down)),
                        form_line_list[1],
                        form_line_list[2],
                        runners_comments[r][1]
                    )
        cnt += 1
        d += 1
        z += 1
        distances.extend(names_and_distance_between_runners_tuple)
        yield distances




def take(n, iterable):
    "Return first n items of the iterable as a list"
    return list(itertools.islice(iterable, n))
        



if __name__ == "__main__":
    A = get_links()
    #List of racecards
    B = next(A)
    #Number of racecards
    LENB = len(B)
    # print(B)
    C = process_links(B)
    V = 0
    # Do this process number of racecards times
    while V < LENB:
        D = next(C)
        LEND = len(D)
        # print(D)
        Y = next(C)
        # print(Y)
        GR1 = get_rows_in_form_table(D)
        BB = get_result_hrefs_finishing_positions(D)
        BERT = 0
        while LEND > BERT:
            GR2 = next(GR1)
            # print(GR2)
            GRH = next(BB)
            # print(GRH)
            FACTOR = len(GRH)
            # print(FACTOR)
            FF = find_distances_between_runners(GRH, Y[BERT])
            COUNTER = 0
            L = 0
            while COUNTER < FACTOR:
                M = take(5, FF)
                d = 0
                z = 0 
                while d <= len(M[3]) - 1:
                    cnt = len([i for i in M[4] if i < -5000])
                    try:
                        r = int(M[1][1]) - 1
                    # deal with PU, UR, DSQ etc
                    except ValueError:
                        r = 5000
                    # if the runner finished 1st
                    
                    if M[1][1] == 1:
                        sum_of_distances = sum(M[4][:z+1])
                        names_and_distance_between_runners_tuple = (
                            M[0],
                            Y[BERT],
                            M[3][d],
                            str(sum_of_distances),
                            GR2[L][1],
                            GR2[L][2],
                            M[2][0][1]
                            )

                    # if the runner did not finish first
                    if M[1][1] != 1:
                        if r == 5000:
                            # cnt = len([i for i in final_distances_beaten_decimal if i < -1000])
                            names_and_distance_between_runners_tuple = (
                                M[0],
                                Y[BERT],
                                M[3][d],
                                GR2[L][1],
                                GR2[L][2],
                                cnt,
                                M[2][cnt][1]
                                )
                        if r != 5000:
                            if z < r:
                                distances_up = M[4][z:r]
                                names_and_distance_between_runners_tuple = (
                                    M[0],
                                    Y[BERT],
                                    M[3][d],
                                    str(-sum(distances_up)),
                                    GR2[L][1],
                                    GR2[L][2],
                                    M[2][r][1]
                                    )
                            if z == r:
                                sum_of_distances = M[4][r]
                                names_and_distance_between_runners_tuple = (
                                    M[0],
                                    Y[BERT],
                                    M[3][d],
                                    str(sum_of_distances),
                                    GR2[L][1],
                                    GR2[L][2],
                                    M[2][r][1]
                                    )

                            if z > r:
                                distances_down = M[4][r:z+1]
                                names_and_distance_between_runners_tuple = (
                                    M[0],
                                    Y[BERT],
                                    M[3][d],
                                    str(sum(distances_down)),
                                    GR2[L][1],
                                    GR2[L][2],
                                    M[2][r][1]
                                )
                    cnt += 1
                    d += 1
                    z += 1
                    print(names_and_distance_between_runners_tuple)
                L += 1
                COUNTER += 1
            BERT += 1
        V += 1
        
            




    




#if __name__ == "__main__":
#    A = get_links()
#    #List of racecards
#    B = next(A)
#    #Number of racecards
#    LENB = len(B)
#    # print(B)
#    C = process_links(B)
#    V = 0
#    # Do this process number of racecards times
#    while V < LENB:
#        D = next(C)
#        LEND = len(D)
#        # print(D)
#        Y = next(C)
#        # print(Y)
#        GR1 = get_rows_in_form_table(D)
#        BB = get_result_hrefs_finishing_positions(D)
#        BERT = 0
#        while LEND > BERT:
#            GR2 = next(GR1)
#            # print(GR2)
#            GRH = next(BB)
#            # print(GRH)
#            FACTOR = len(GRH)
#            # print(FACTOR)
#            FF = find_distances_between_runners(GRH, Y[BERT])
#            COUNTER = 0
#            FORM_COUNTER = 0
#            while COUNTER < FACTOR:
#                M = take(5, FF)
#                CC = calculate_distances_between_runners(M[0], M[1], M[2], M[3], Y[BERT], GR2[FORM_COUNTER], M[4])
#                MM = take(len(M[3]), CC)
#                print(MM)
#                # print("\n")
#                COUNTER += 1
#                FORM_COUNTER += 1
#            BERT += 1
#        V += 1
        







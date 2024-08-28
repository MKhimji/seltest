"""

Web scraping

"""
import configparser
import csv
import os
import stat
import time
import re
import itertools
import psutil
from fractions import Fraction
from selenium import webdriver
from selenium.webdriver.firefox.firefox_binary import FirefoxBinary
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from unidecode import unidecode
import requests
from slugify import slugify
from lxml import html
import psycopg2


def take(n, iterable):

    "Return first n items of the iterable as a list"

    return list(itertools.islice(iterable, n))

def scale_mile_furlong(distance):

    """
    Convert a distance like "6f", "1m1f", "2m1/2f", or "7 1/2f" into a numerical value.

    Examples:
    6f -> 6
    1m1f -> 9
    71/2f -> 7.5
    1m4f -> 12
    3m1f -> 25
    3m21/2f -> 26.5
    2m1/2f -> 16.5
    """

    try:
        # Clean and normalize the input
        distance = unidecode(distance).strip().lower()

        miles = 0
        furlongs = 0

        # Extract miles (e.g., "1m", "2m")
        if 'm' in distance:
            miles_part = distance.split('m')[0].strip()
            miles = int(miles_part) * 8  # Convert miles to furlongs
            distance = distance.split('m')[1].strip()  # Remainder after miles

        # Extract furlongs (e.g., "6f", "7 1/2f")
        if 'f' in distance:
            furlong_part = distance.replace('f', '').strip()

            # Handle cases like "7 1/2f"
            if ' ' in furlong_part:
                parts = furlong_part.split()
                furlongs = int(parts[0]) + float(Fraction(parts[1]))
            else:
                furlongs = float(Fraction(furlong_part))

        # Add miles and furlongs together
        scale_distance = miles + furlongs
        return scale_distance

    except Exception as e:
        print(f"Error processing distance '{distance}': {e}")
        return None  # Return None or handle the error as needed


def form_headers_and_query():

    # request_headers and sql used in
    # get_rows_in_form_table and
    # and get_result_hrefs_finishing_positions

    form_profile_headers = {
        'Accept': 'application/json, text/plain, */*',
        'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; '
                      'Linux x86_64; rv:105.0) Gecko/20100101 '
                      'Firefox/105.0',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Dest': 'empty',
        'dnt': '1'
    }
    # Not interested in form_id but the existence of record
 
    look_for_form_id = '''
                SELECT form_id
                FROM DISTANCES
                WHERE event_raceInstanceUID = %s
                AND event_date = %s
                AND event_location = %s
                AND event_class = %s
                AND event_distance = %s
                AND event_going = %s
                AND runner_id = %s
                '''
    return form_profile_headers, look_for_form_id
   

def get_links():

    """
    Get all relevant racecards from base_url

    """

    headers = {
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; '
                      'Linux x86_64; rv:105.0) Gecko/20100101 '
                      'Firefox/105.0',
        'Accept': 'text/html,application/xhtml+xml,'
                  'application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8, '
                  'application/signed-exchange;v=b3;q=0.9',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-User': '?1',
        'Sec-Fetch-Dest': 'document',
        'dnt': '1'
        }
    response = requests.get(f'https://racingpost.com/racecards/', headers=headers)
    string_response = html.fromstring(response.content)
    links = list(string_response.iterlinks())
    all_racecards_list = ['https://racingpost.com' + link[2] for link in links
                          if re.search(r'\d{4}-\d{2}-\d{2}/\d{6,9}', link[2])]
    racecards = []
    counter = 0
    while counter < len(all_racecards_list):
        with open('course_list.txt', 'r') as course_list:
            course = all_racecards_list[counter].split("/")[5]
            contents = course_list.read()
            if course in contents:
                racecards.append(all_racecards_list[counter])
        counter += 1
    yield racecards


def process_links(racecards):

    """
    filter links to remove 2yo, 3yo NHFR etc
    yield the next step in process which is to get
    form profiles of invidivual runners

    """

    # headers to use for request to /data/accordion
    headers_api_request = {
        'Accept': '*/*',
        'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; '
                      'Linux x86_64; rv:105.0) Gecko/20100101 '
                      'Firefox/105.0',
        'X-Requested-With': 'XMLHttpRequest',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Dest': 'empty',
        'dnt': '1'
        }

    # headers to use for requests to /racecard_href and /results
    headers_racecard_href = {
        'Upgrade-Insecure-Requests': '1',

        'User-Agent': 'Mozilla/5.0 (X11; Ubuntu; '
                      'Linux x86_64; rv:105.0) Gecko/20100101 '
                      'Firefox/105.0',
        'Accept': 'text/html,application/xhtml+xml, '
                  'application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8, '
                  'application/signed-exchange;v=b3;q=0.9',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-User': '?1',
        'Sec-Fetch-Dest': 'document',
        'dnt': '1'
        }

    for racecard_href in racecards:

        # /data/accordion/racecard_id
        # Need to use this api url as main racecard doesnt
        # retrieve all runners at all times.

        racecard_api_href = f'{BASE_URL}/racecards/data/accordion/' \
                            f'{racecard_href.split("/")[7]}'

        try:
            response = requests.get(racecard_href,
                                    headers=headers_racecard_href)
            response.raise_for_status()
            string_response = html.fromstring(response.content)

            racecard_location = string_response.xpath(
                "//h1[contains(@data-test-selector, 'RC-courseHeader__name')]")[0]
            racecard_location_text = racecard_location.text.strip()
            racecard_distance = string_response.xpath(
                "//strong[contains(@class, 'RC-cardHeader__distance')]")[0]
            racecard_distance_text = racecard_distance.text.strip()
            racecard_time = string_response.xpath(
                "//span[contains(@data-test-selector, 'RC-courseHeader__time')]")[0]
            racecard_time_text = racecard_time.text.strip()
            # racecard_time_loc_distance = (
            #         racecard_time_text.strip(), 
            #         racecard_location_text.strip(), 
            #         racecard_distance_text.strip()
            #     )
            racecard_time_loc_distance = f"{racecard_location_text}-{racecard_time_text}-{racecard_distance_text}"

            racecard_description = string_response.xpath(
                "//span[contains(@data-test-selector, "
                "'RC-header__raceInstanceTitle')]")[0]
            racecard_age_bracket = string_response.xpath(
                "//span[contains(@data-test-selector, 'RC-header__rpAges')]")
            age = racecard_age_bracket[0].text.strip()
            exclude = re.search("Maiden|Novice|Novices'|Juvenile|Nursery",
                                racecard_description.text)
            nh_flat = ["National Hunt Flat Race"]
            # exclude (2yo), (2yo 0-x), (3yo), (3yo 0-x) & NH flat
            # use this to look at one event only
            # if re.match("Athelstaneford - Birthplace Of The Saltire Handicap Hurdle (Northern Lights Two Mile Series Qual')", racecard_description.text):
            if not (re.match(r'^\(2yo\)|\(3yo\)$', age)
                    or re.match(r'^\([2-3]yo 0-\d{2,3}\)$', age)
                    or nh_flat[0] in racecard_description.text
                    or exclude
                    ):
                try:
                    api_response = requests.get(
                        racecard_api_href,
                        headers=headers_api_request)
                    api_response.raise_for_status()
                    string_api_response = html.fromstring(
                        api_response.content)
                    links = list(string_api_response.iterlinks())
                    # lst: https://www.racingpost.com/profile/tab/horse/1584491/kaths-lustre/form
                    lst = [f'/{link[2].split("/")[1]}/tab{link[2][8:]}'
                           .split("#")[0] for link in links
                           if re.search("race-id", link[2])]
                    seen = set()
                    form_links = [f'{BASE_URL}{x}/form' for x in lst
                                  if not (x in seen or seen.add(x))]
                    names_of_runners = [{'name': y.split("/")[7],
                                         'runner_id': int(y.split("/")[6])}
                                        for y in form_links]
                    data = (
                        list(
                            zip(
                                [x['runner_id'] for x in names_of_runners],
                                [x['name'] for x in names_of_runners]
                                )
                            )
                        )

                    look_for_runners = '''
                        INSERT INTO RUNNERS
                        OVERRIDING SYSTEM VALUE
                        VALUES (%s, %s)
                        ON CONFLICT (runner_id)
                        DO NOTHING;
                        '''
                    for runner_id_and_runner in data:
                        CUR.execute(look_for_runners, runner_id_and_runner)
                        CON.commit()
                except (requests.ConnectTimeout, requests.HTTPError,
                        requests.ReadTimeout, requests.Timeout,
                        requests.ConnectionError) as e:
                    print(e)

                racecard_distance_text = scale_mile_furlong(
                    racecard_distance.text)
                yield form_links
                yield names_of_runners
                yield racecard_distance_text
                yield racecard_time_loc_distance
        except (requests.ConnectTimeout, requests.HTTPError,
                requests.ReadTimeout, requests.Timeout,
                requests.ConnectionError) as e:
            print(e)


def get_rows_in_form_table(form_links):

    """

    Start building tuple using form data and
    check DB to see whether scraping is required or not

    """
    request_headers = form_headers_and_query()[0]
    sql = form_headers_and_query()[1]


    # Each form_link is a dictionary of dictionaries or sth 
    # So you're not requesting for each individual bit of form
    # As all the form data for a runner is all contained on that
    # one page, but you are requesting a form_link i.e a dictionary
    # of dictionaries for each runner

    for form_link in form_links:
        form_line_list = []
        try:
            response = requests.get(form_link, headers=request_headers)
            # time.sleep(10)
            json_response = response.json()
            dict_attr = json_response['form']
            for attr in dict_attr:
                # if dict_attr[attr]['raceOutcomeCode'] == 0:
                # dict_attr[attr]['raceOutcomeCode'] = 'PU'
                # filter out 2yo form, void events, non-runners
                if not (dict_attr[attr]['agesAllowedDesc'] == '2yo'
                        or dict_attr[attr]['raceOutcomeCode'] == 'NR'
                        or dict_attr[attr]['raceOutcomeCode'] == 'VOI'
                        or re.search("PTP|NHF",
                                     dict_attr[attr]['raceDescription'])
                        ):
                    form_line = (
                        dict_attr[attr]['raceInstanceUid'],
                        dict_attr[attr]['raceDatetime'][0:10],
                        dict_attr[attr]['courseStyleName'],
                        dict_attr[attr]['raceDescription'],
                        dict_attr[attr]['distanceFurlong'],
                        dict_attr[attr]['goingTypeServicesDesc'],
                        dict_attr[attr]['rpCloseUpComment']
                        )

                    # check to see if row already exists
                    # in distances table

                    # unpack it first using *
                    # secondly, need to leave the comment out
                    # which is the reason for the [:-1]
                    # due to some european form not having comments
                    # E.G Say we have this row already in distances db
                    # (15675, 'date', 'location' .... 'None')
                    # where dict_attr['rpCloseUpComment'] = 'None'
                    # The next time we run get_rows_in_form_table
                    # the sql will be looking for a row that matches
                    # the row stated above to see if it needs to be 
                    # inserted into the db or not and it will 
                    # insert the same row above with the last entry
                    # being None instead of 'None' which is what we don't
                    # want as its a duplicate.

                    data = (*form_line[:-1], int(form_link.split("/")[6]))
                    CUR.execute(sql, data)

                    # if no such row exists, append to list
                    # else go back to for attr in dict_attr
                    # and check to see if next form_line is in db

                    if len(CUR.fetchall()) == 0:
                        form_line_list.append(form_line)
                    else:
                        continue
            yield form_line_list

        except (requests.ConnectTimeout, requests.HTTPError,
                requests.ReadTimeout, requests.Timeout,
                requests.ConnectionError) as e:
            print(e)


def get_result_hrefs_finishing_positions(form_links):

    """

    Build result href's and finishing positions from the same json_response as
    get_rows_in_form_table

    """

    request_headers = form_headers_and_query()[0]
    sql = form_headers_and_query()[1]

    for form_link in form_links:
        href_and_pos_list = []
        try:
            response = requests.get(form_link, headers=request_headers)
            json_response = response.json()
            dict_attr = json_response['form']
            for attr in dict_attr:
                if not (dict_attr[attr]['agesAllowedDesc'] == '2yo'
                        or dict_attr[attr]['raceOutcomeCode'] == 'NR'
                        or dict_attr[attr]['raceOutcomeCode'] == 'VOI'
                        or re.search("PTP|NHF",
                                     dict_attr[attr]['raceDescription'])
                        ):
                    form_line = (
                        dict_attr[attr]['raceInstanceUid'],
                        dict_attr[attr]['raceDatetime'][0:10],
                        dict_attr[attr]['courseStyleName'],
                        dict_attr[attr]['raceDescription'],
                        dict_attr[attr]['distanceFurlong'],
                        dict_attr[attr]['goingTypeServicesDesc'],
                        dict_attr[attr]['rpCloseUpComment']
                        )

                    data = (*form_line[:-1], int(form_link.split("/")[6]))
                    CUR.execute(sql, data)
                    if len(CUR.fetchall()) == 0:
                        try:
                            href_and_pos = (
                                f'{BASE_URL}/results'
                                f'/{dict_attr[attr]["courseUid"]}'
                                f'/{slugify(dict_attr[attr]["courseStyleName"])}'
                                f'/{dict_attr[attr]["raceDatetime"][0:10]}'
                                f'/{dict_attr[attr]["raceInstanceUid"]}',
                                int(f'{dict_attr[attr]["raceOutcomeCode"]}')
                                )
                            print(href_and_pos)
                        except ValueError:
                            # assign a number to the finishing pos
                            # even if PU, DSQ, BD...
                            # by going to actual results page

                            BROWSER.get(
                                f'{BASE_URL}/results'
                                f'/{dict_attr[attr]["courseUid"]}'
                                f'/{slugify(dict_attr[attr]["courseStyleName"])}'
                                f'/{dict_attr[attr]["raceDatetime"][0:10]}'
                                f'/{dict_attr[attr]["raceInstanceUid"]}')
                                                    
                            try:
                                element = WebDriverWait(BROWSER, 20).until(
                                    EC.presence_of_element_located((By.CLASS_NAME, "rp-horseTable__horse__name"))
                                     )
                            except WebDriverException as e:
                                print(e)

                            runners_in_results = BROWSER.find_elements(By.XPATH,
                                "//a[contains(@class, "
                                "'rp-horseTable__horse__name')]")

                            # runners_in_results returns the order
                            # automatically so just get the index
                            # then add 1 because indexes start at 0 and
                            # finishing positions obv start at 1

                            list_of_runners = []
                            for runner in runners_in_results:
                                # Added a check to prevent :
                                # AttributeError: 'NoneType' object has no
                                # attribute 'rsplit'
                                if runner.text:
                                    slugify_runner_text = (
                                        (runner.text).rsplit(" ", 1)[0]) \
                                         .replace(" ", "-")\
                                         .replace("'", "").lower()

                                    list_of_runners.append(slugify_runner_text)
                            # for edge case where only 1 runner finished
                            # or foreign form where it the results are 
                            # incomplete : check there is more than 1 runner
                            if len(list_of_runners) > 1:
                                for runner in list_of_runners:
                                    if runner == form_link.split("/")[7]:
                                        # assign a number to the finishing pos
                                        # even if runner finished PU, DSQ etc
                                        pos_of_runner = list_of_runners.index(
                                            form_link.split("/")[7]) + 1
                            else:
                                continue
                            href_and_pos = (
                                f'{BASE_URL}/results'
                                f'/{dict_attr[attr]["courseUid"]}'
                                f'/{slugify(dict_attr[attr]["courseStyleName"])}'
                                f'/{dict_attr[attr]["raceDatetime"][0:10]}'
                                f'/{dict_attr[attr]["raceInstanceUid"]}',
                                pos_of_runner)

                        href_and_pos_list.append(href_and_pos)
                    else:
                        continue
            yield href_and_pos_list
        except (requests.ConnectTimeout, requests.HTTPError,
                requests.ReadTimeout, requests.Timeout,
                requests.ConnectionError) as e:
            print(e)

# Now on results page


def find_distances_between_runners(href_and_pos_list, names_of_runners):

    j = 0
    while len(href_and_pos_list) > j:
        BROWSER.get(href_and_pos_list[j][0])
        # ind = href_and_pos_list.index(href_and_pos_list[j][0])
        try:
            element_name = WebDriverWait(BROWSER, 20).until(
                EC.presence_of_element_located((By.CLASS_NAME, "rp-horseTable__horse__name"))
                )
            element_length = WebDriverWait(BROWSER, 20).until(
                EC.presence_of_element_located((By.CLASS_NAME, "rp-horseTable__pos__length"))
            )
        except WebDriverException as e:
            print(e)

        runners_in_results_href = BROWSER.find_elements(By.XPATH,
            "//a[contains(@class, 'rp-horseTable__horse__name')]"
            )
        distance_beaten = BROWSER.find_elements(By.XPATH,
            "//span[contains(@class, 'rp-horseTable__pos__length')]"
            )
        # if not distance_beaten:
        #     del href_and_pos_list[ind]
        # if distance_beaten:
        result_runners = []
        final_distances_beaten = []
        final_distances_beaten_decimal = []
        for runner in runners_in_results_href:
            if runner.text:
                slugify_runner_text = ((runner.text).rsplit(" ", 1)[0])\
                    .replace(" ", "-")\
                    .replace("'", "")\
                    .lower()
                if slugify_runner_text != names_of_runners:
                    result_runners.append(slugify_runner_text)
        yield result_runners
        distances_beaten = [distance.text for distance in distance_beaten]

        for final_distance in distances_beaten:
            final_isolated_distance = final_distance.split("[")[0]
            final_isolated_distance_no_whitespace = \
                final_isolated_distance.strip()
            final_distances_beaten.append(
                final_isolated_distance_no_whitespace
                )

        # x == '' means PU, UR, DSQ
        final_distances_beaten[:] = [
            ('0' if x in ('nk', 'hd', 'sh', 'nse',
                          'shd', 'dist', 'dht', 'snk')
             else ('5000' if x == '' else x))
            for x in final_distances_beaten
            ]

        for f_d_b in final_distances_beaten[:][1:]:
            final_distance_decimal = float(sum(
                Fraction(y) for y in unidecode(f_d_b).split()
                ))
            final_distances_beaten_decimal.append(final_distance_decimal)
        yield final_distances_beaten_decimal
        j += 1


if __name__ == "__main__":

    # selenium firefox webdriver options

    OPTIONS = Options()
    OPTIONS.add_argument("--headless") 
    OPTIONS.log.level = 'trace'

    OPTIONS.add_argument('--user-agent=Mozilla/5.0 (X11; Linux i686; rv:105.0) Gecko/20100101 Firefox/105.0')
    OPTIONS.add_argument('--Upgrade-Insecure-Requests=1')
    OPTIONS.add_argument('--Accept=text/html,application/xhtml+xml,'
                         'application/xml;q=0.9,image/webp, '
                         'image/apng,*/*;q=0.8, '
                         'application/signed-exchange;v=b3;q=0.9')
    OPTIONS.add_argument('Sec-Fetch-Site=same-origin')
    OPTIONS.add_argument('Sec-Fetch-Mode=Naviagate')
    OPTIONS.add_argument('Sec-Fetch-User=?1')
    OPTIONS.add_argument('Sec-Fetch-Dest=document')
    OPTIONS.add_argument('dnt=1')

    # config for db access/urls
    CONFIG = configparser.ConfigParser()
    CONFIG.read('config.ini')

    # common url used throughout
    BASE_URL = f'{CONFIG["web"]["url"]}'

    # tables for sql output
    FILENAMES = {
        'tb': 'table.csv', 'tb1': 'table1.csv',
        'tb2': 'table2.csv', 'tb3': 'table3.csv',
        }


    for k, fname in FILENAMES.items():
        file_path = f'/tmp/{fname}'
    try:
        with open(file_path, 'r') as file:
            os.chmod(file_path, stat.S_IWOTH | stat.S_IRWXU)
    except FileNotFoundError:
        with open(file_path, 'w') as file:
            os.chmod(file_path, stat.S_IWOTH | stat.S_IRWXU)

    # current working directory
    # CWD = os.getcwd()


    # create connection with db
    CON = psycopg2.connect(
        f'dbname={CONFIG["db"]["dbname"]} '
        f'user={CONFIG["db"]["user"]} '
        f'password={CONFIG["db"]["password"]}'
        )

    CUR = CON.cursor()

    # ********************** #
    # For development
    # psycopg2.errors.DependentObjectsStillExist:
    # cannot drop table runners because other objects depend on it
    # DETAIL:  constraint fk_runners on table distances
    # depends on table runners

    # drop_runners_table = '''
    # DROP TABLE runners CASCADE;
    # '''
    # CUR.execute(drop_runners_table)
    # CON.commit()

    # ********************** #

    # create_runners = '''DROP TABLE IF EXISTS RUNNERS;
    # CREATE TABLE runners(
    # runner_id INT PRIMARY KEY,
    # runner VARCHAR(50)
    # )
    # '''

    # CUR.execute(create_runners)
    # CON.commit()

    # create_distances = '''DROP TABLE IF EXISTS DISTANCES;
    # CREATE TABLE distances(
    # form_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    # event_raceInstanceUID INT,
    # event_date DATE,
    # event_location TEXT,
    # event_class TEXT,
    # event_distance REAL,
    # event_going TEXT,
    # runner_id INT,
    # runner_1 TEXT,
    # runner_2 TEXT,
    # runner_2_id INT,
    # distance_beaten REAL,
    # runner_comment TEXT,
    # CONSTRAINT fk_runners
    #     FOREIGN KEY(runner_id)
    #         REFERENCES RUNNERS(runner_id)
    #         ON DELETE CASCADE
    # )
    # '''

    # CUR.execute(create_distances)
    # CON.commit()

    # BROWSER = webdriver.Firefox(options=OPTIONS)
    A = get_links()
    B = next(A)  # List of racecards
    LENB = len(B)  # Number of racecards
    C = process_links(B)
    V = 0
    # Do this process number of racecards times

    BROWSER = webdriver.Firefox(options=OPTIONS)
    while V < LENB:
        D = next(C)  # form profile hrefs
        LEND = len(D)
        Y = next(C)  # {names : id's_of_runners}
        print(Y)
        RD = next(C)  # racecard_distance_text
        TIME_LOC_DISTANCE = next(C)
        # put list of all filtered racecards here?

        BERT = 0
        GR1 = get_rows_in_form_table(D)
        BB = get_result_hrefs_finishing_positions(D)
        BROWSER.quit()
        BROWSER = webdriver.Firefox(options=OPTIONS)
        while LEND > BERT:
            GR2 = next(GR1)
            GRH = next(BB)
            FACTOR = len(GRH)
            FF = find_distances_between_runners(GRH, Y[BERT]['name'])
            COUNTER = 0
            L = 0
            # use counter < 1 instead of counter < factor 
            # to take only one form line
            # to get to the end of the while loop quicker
            # to see outcome of sql quicker/other debugging
            BROWSER.quit()
            BROWSER = webdriver.Firefox(options=OPTIONS)
            while COUNTER < FACTOR:
                M = take(2, FF)
                N = 0
                Z = 0
                while N <= len(M[0]) - 1:
                    R = int(GRH[L][1]) - 1

                    # could return 2 id's if there
                    # exists two runners with the same name
                    # but different id's

                    GET_RUNNER_2_ID = '''
                            SELECT runner_id
                              FROM RUNNERS
                             WHERE runner = %s
                            '''
                    MEMBER_OF_RESULT_RUNNERS = (M[0][N], )
                    CUR.execute(GET_RUNNER_2_ID,
                                MEMBER_OF_RESULT_RUNNERS)
                    ID_RUNNER2 = CUR.fetchone()
                    COMMON_DATA = (
                        GR2[L][0],
                        GR2[L][1],
                        GR2[L][2],
                        GR2[L][3],
                        GR2[L][4],
                        GR2[L][5],
                        Y[BERT]['runner_id'],
                        Y[BERT]['name'],
                        M[0][N],
                        ID_RUNNER2
                        )

                    # if the runner finished first

                    if GRH[L][1] == 1:
                        SUM_OF_DISTANCES = sum(M[1][:Z+1])
                        FORM_ROW = (
                            *COMMON_DATA,
                            str(SUM_OF_DISTANCES),
                            GR2[L][6]
                        )

                    # if the runner did not finish first

                    if GRH[L][1] != 1:
                        if Z < R:
                            DISTANCES_UP = M[1][Z:R]
                            FORM_ROW = (
                                *COMMON_DATA,
                                str(-sum(DISTANCES_UP)),
                                GR2[L][6]
                            )
                        if Z == R:
                            SUM_OF_DISTANCES = M[1][R]
                            FORM_ROW = (
                                *COMMON_DATA,
                                str(SUM_OF_DISTANCES),
                                GR2[L][6]
                            )
                        if Z > R:
                            DISTANCES_DOWN = M[1][R:Z+1]
                            FORM_ROW = (
                                *COMMON_DATA,
                                str(sum(DISTANCES_DOWN)),
                                GR2[L][6]
                                )
                    N += 1
                    Z += 1
                    print(FORM_ROW)
                    INSERT_FORM_ROW = '''
                                 INSERT INTO DISTANCES(
                                 event_raceInstanceUID,
                                 event_date, event_location,
                                 event_class, event_distance,
                                 event_going, runner_id, runner_1,
                                 runner_2, runner_2_id,
                                 distance_beaten,
                                 runner_comment)
                                 VALUES (
                                 %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                                 );
                                 '''
                    CUR.execute(
                        INSERT_FORM_ROW,
                        FORM_ROW
                        )
                    CON.commit()
                L += 1
                COUNTER += 1
            BERT += 1
        BROWSER.quit()

        # In the SQL statements below ANY doesn't work
        # with lists so convert to tuple.

        RUNNER_IDS = tuple([x['runner_id'] for x in Y])
        # print(RUNNER_IDS)

        # Do the SQL for one racecard at a time after we
        # have got form for all the runners instead of doing it
        # after each runner as we will have missing results
        # until the db starts to build up

        # needed to create variable 'COMMAND' as quick fix
        # for error in following sql statements

        COMMAND = f'cat >> /tmp/{fname}'
        # COMMANDS = [f'cat >> {CWD}/{fname}' for k, fname in FILENAMES.items()]

        # COMMANDS = [f'/tmp/{fname}' for k, fname in FILENAMES.items()]
        COMMANDS = [f'cat >> /tmp/{fname}' for k, fname in FILENAMES.items()]


        # ----------------------------------------------------------- #

        # Brief descripion of what SQL is doing :

        # A Beat B
        # E beat B
        # where B is some runner in distances table
        # and A and E are in RUNNER_IDS(
        # or in the RUNNERS db
        # Allows to compare distances beaten by another
        # fixed runner

        # IMPORTANT : How to read DISTANCES table
        #             negative distance means runner_id lost
        #             positive distance means runner_id won
        #             E.G ----------------------------------------
        #                 runner_id   runner_2_id  distance_beaten
        #                 ----------------------------------------
        #                 978623      234356       -5
        #             should be read as 978623 lost to 234356 by 5
        #             if the -5 was +5 then read as 978623 beat 234356 by 5

        # ----------------------------------------------------------- #

        # find when runners from current racecard
        # have faced each other in the SAME events
        # and won/lost against some other runner
        # also in the current racecard
        for k, fname in FILENAMES.items():
            file_path = f'/tmp/{fname}'
            with open(file_path, 'a', newline='') as file:
                writer = csv.writer(file)
                writer.writerow([TIME_LOC_DISTANCE, '', '', ''])
                writer.writerow(['event_date', 'event_location', 'event_class', 'event_distance','event_going','runner_1', 'runner_2', 'distance_beaten', 'comment'])



        SAME_EVENT = '''

                    SELECT D1.event_date, D1.event_location,
                           D1.event_class, D1.event_distance,
                           D1.event_going, D1.runner_1,
                           D1.runner_2, D1.distance_beaten,
                           D1.runner_comment,
                           D2.event_date, D2.event_location,
                           D2.event_class, D2.event_distance,
                           D2.event_going, D2.runner_1,
                           D2.runner_2, D2.distance_beaten,
                           D2.runner_comment
                      FROM DISTANCES D1
                INNER JOIN DISTANCES D2
                        ON D1.runner_2_id = D2.runner_2_id
                       AND D1.runner_id != D2.runner_id
                       AND D1.event_raceInstanceUID =\
                           D2.event_raceInstanceUID
                     WHERE D1.runner_id IN %s
                       AND D2.runner_id IN %s
                       AND D1.runner_2_id IN %s
                       AND D2.runner_2_id IN %s
                       AND CASE
                             WHEN %s BETWEEN 4.8 AND 5.6
                             THEN D1.event_distance BETWEEN 4.5 AND 5.6
                             AND D2.event_distance BETWEEN 4.5 AND 5.6

                             WHEN %s BETWEEN 5.8 AND 6.6
                             THEN D1.event_distance BETWEEN 5.8 AND 6.6
                             AND D2.event_distance BETWEEN 5.8 AND 6.6

                             WHEN %s BETWEEN 6.8 AND 7.6
                             THEN D1.event_distance BETWEEN 6.8 AND 7.6
                             AND D2.event_distance BETWEEN 6.8 AND 7.6

                             WHEN %s BETWEEN 7.8 AND 8.6
                             THEN D1.event_distance BETWEEN 7.8 AND 8.6
                             AND D2.event_distance BETWEEN 7.8 AND 8.6

                             WHEN %s BETWEEN 8.8 AND 9.6
                             THEN D1.event_distance BETWEEN
                                  8.8 AND 10.2
                                  AND D2.event_distance BETWEEN
                                  8.8 AND 10.2

                             WHEN %s BETWEEN 10.8 AND 12.5
                             THEN D1.event_distance BETWEEN
                                  10.8 AND 12.5
                                  AND D2.event_distance BETWEEN
                                  10.8 AND 12.5

                             WHEN %s BETWEEN 12.8 AND 14.5
                             THEN D1.event_distance BETWEEN
                                  12.8 AND 14.5
                                  AND D2.event_distance BETWEEN
                                  12.8 AND 14.5

                             WHEN %s BETWEEN 14.8 AND 17.3
                             THEN D1.event_distance BETWEEN
                                  14.8 AND 17.3
                                  AND D2.event_distance
                                  BETWEEN 14.8 AND 17.3

                             WHEN %s BETWEEN 17.4 AND 18.6
                             THEN D1.event_distance BETWEEN
                                  17.4 AND 18.6
                                  AND D2.event_distance BETWEEN
                                  17.4 AND 18.6

                             WHEN %s BETWEEN 19 AND 21.5
                                  THEN D1.event_distance BETWEEN
                                  19 AND 21.5
                                  AND D2.event_distance BETWEEN
                                  19 AND 21.5

                             WHEN %s BETWEEN 21.6 AND 37
                             THEN D1.event_distance BETWEEN 21.6 AND 37
                             AND D2.event_distance BETWEEN 21.6 AND 37
                             ELSE NULL
                           END
                         ORDER BY D1.runner_1, D1.distance_beaten;

                     '''

        for k, fname in FILENAMES.items():
            file_path = f'/tmp/{fname}'
            try:
                CUR.execute(
                    SAME_EVENT,
                    (RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RD, RD, RD, RD,
                     RD, RD, RD, RD, RD, RD, RD)
                    )

                rows = CUR.fetchall()

                #Write the query results to the CSV file
                with open(file_path, 'a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerows(rows)
            except psycopg2.Error as e:
                print(f"SQL error: {e}")

        # find when runners from current racecard
        # have faced each other in DIFFERENT events
        # and won/lost against some other runner
        # also in the current racecard

        NOT_SAME_EVENT = '''

                            SELECT D1.event_date, D1.event_location,
                                   D1.event_class, D1.event_distance,
                                   D1.event_going, D1.runner_1,
                                   D1.runner_2, D1.distance_beaten,
                                   D1.runner_comment,
                                   D2.event_date, D2.event_location,
                                   D2.event_class, D2.event_distance,
                                   D2.event_going, D2.runner_1,
                                   D2.runner_2, D2.distance_beaten,
                                   D2.runner_comment
                              FROM DISTANCES D1
                             INNER JOIN DISTANCES D2
                                ON D1.runner_2_id = D2.runner_2_id
                               AND D1.runner_id != D2.runner_id
                               AND D1.event_raceInstanceUID !=\
                                   D2.event_raceInstanceUID

                             WHERE D1.runner_id IN %s
                               AND D2.runner_id IN %s
                               AND D1.runner_2_id IN %s
                               AND D2.runner_2_id IN %s

                               AND CASE
                                     WHEN %s BETWEEN 4.8 AND 5.6
                                     THEN D1.event_distance BETWEEN 4.5 AND 5.6
                                     AND D2.event_distance BETWEEN 4.5 AND 5.6

                                     WHEN %s BETWEEN 5.8 AND 6.6
                                     THEN D1.event_distance BETWEEN 5.8 AND 6.6
                                     AND D2.event_distance BETWEEN 5.8 AND 6.6

                                     WHEN %s BETWEEN 6.8 AND 7.6
                                     THEN D1.event_distance BETWEEN 6.8 AND 7.6
                                     AND D2.event_distance BETWEEN 6.8 AND 7.6

                                     WHEN %s BETWEEN 7.8 AND 8.6
                                     THEN D1.event_distance BETWEEN 7.8 AND 8.6
                                     AND D2.event_distance BETWEEN 7.8 AND 8.6

                                     WHEN %s BETWEEN 8.8 AND 9.6
                                     THEN D1.event_distance BETWEEN
                                          8.8 AND 10.2
                                          AND D2.event_distance BETWEEN
                                          8.8 AND 10.2

                                     WHEN %s BETWEEN 10.8 AND 12.5
                                     THEN D1.event_distance BETWEEN
                                          10.8 AND 12.5
                                          AND D2.event_distance BETWEEN
                                          10.8 AND 12.5

                                     WHEN %s BETWEEN 12.8 AND 14.5
                                     THEN D1.event_distance BETWEEN
                                          12.8 AND 14.5
                                          AND D2.event_distance BETWEEN
                                          12.8 AND 14.5

                                     WHEN %s BETWEEN 14.8 AND 17.3
                                     THEN D1.event_distance BETWEEN
                                          14.8 AND 17.3
                                          AND D2.event_distance
                                          BETWEEN 14.8 AND 17.3

                                     WHEN %s BETWEEN 17.4 AND 18.6
                                     THEN D1.event_distance BETWEEN
                                          17.4 AND 18.6
                                          AND D2.event_distance BETWEEN
                                          17.4 AND 18.6

                                     WHEN %s BETWEEN 19 AND 21.5
                                          THEN D1.event_distance BETWEEN
                                          19 AND 21.5
                                          AND D2.event_distance BETWEEN
                                          19 AND 21.5

                                     WHEN %s BETWEEN 21.6 AND 37
                                     THEN D1.event_distance BETWEEN 21.6 AND 37
                                     AND D2.event_distance BETWEEN 21.6 AND 37
                                     ELSE NULL
                                   END
                                 ORDER BY D1.runner_1, D1.distance_beaten;   
                         '''

        for k, fname in FILENAMES.items():
            file_path = f'/tmp/{fname}'
            try:
                CUR.execute(
                    NOT_SAME_EVENT,
                    (RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RD, RD, RD, RD,
                    RD, RD, RD, RD, RD, RD, RD)
                    )

                rows = CUR.fetchall()

                #Write the query results to the CSV file
                with open(file_path, 'a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerows(rows)
            except psycopg2.Error as e:
                print(f"SQL error: {e}")

        # find when runners from current racecard
        # have won/lost against some other runner from RUNNERS table
        # but not in RUNNER_IDS(as we already have them from above)
        # in the SAME event

        SAME_EVENT_AGAINST_RUNNERS_IN_DB = '''

                            SELECT D1.event_date, D1.event_location,
                                   D1.event_class, D1.event_distance,
                                   D1.event_going, D1.runner_1,
                                   D1.runner_2, D1.distance_beaten,
                                   D1.runner_comment,
                                   D2.event_date, D2.event_location,
                                   D2.event_class, D2.event_distance,
                                   D2.event_going, D2.runner_1,
                                   D2.runner_2, D2.distance_beaten,
                                   D2.runner_comment
                              FROM DISTANCES D1
                             INNER JOIN DISTANCES D2
                                ON D1.runner_2_id = D2.runner_2_id
                               AND D1.runner_id != D2.runner_id
                             WHERE D1.runner_id IN %s
                               AND D2.runner_id IN %s
                               AND D1.runner_2_id = ANY (SELECT runner_id
                                                           FROM RUNNERS
                                                          WHERE runner_id
                                                         NOT IN %s)
                               AND D2.runner_2_id = ANY (SELECT runner_id
                                                           FROM RUNNERS
                                                          WHERE runner_id
                                                         NOT IN %s)

                               AND D1.event_raceInstanceUID =\
                                   D2.event_raceInstanceUID

                               AND CASE
                                     WHEN %s BETWEEN 4.8 AND 5.6
                                     THEN D1.event_distance BETWEEN 4.5 AND 5.6
                                     AND D2.event_distance BETWEEN 4.5 AND 5.6

                                     WHEN %s BETWEEN 5.8 AND 6.6
                                     THEN D1.event_distance BETWEEN 5.8 AND 6.6
                                     AND D2.event_distance BETWEEN 5.8 AND 6.6

                                     WHEN %s BETWEEN 6.8 AND 7.6
                                     THEN D1.event_distance BETWEEN 6.8 AND 7.6
                                     AND D2.event_distance BETWEEN 6.8 AND 7.6

                                     WHEN %s BETWEEN 7.8 AND 8.6
                                     THEN D1.event_distance BETWEEN 7.8 AND 8.6
                                     AND D2.event_distance BETWEEN 7.8 AND 8.6

                                     WHEN %s BETWEEN 8.8 AND 9.6
                                     THEN D1.event_distance BETWEEN
                                          8.8 AND 10.2
                                          AND D2.event_distance BETWEEN
                                          8.8 AND 10.2

                                     WHEN %s BETWEEN 10.8 AND 12.5
                                     THEN D1.event_distance BETWEEN
                                          10.8 AND 12.5
                                          AND D2.event_distance BETWEEN
                                          10.8 AND 12.5

                                     WHEN %s BETWEEN 12.8 AND 14.5
                                     THEN D1.event_distance BETWEEN
                                          12.8 AND 14.5
                                          AND D2.event_distance BETWEEN
                                          12.8 AND 14.5

                                     WHEN %s BETWEEN 14.8 AND 17.3
                                     THEN D1.event_distance BETWEEN
                                          14.8 AND 17.3
                                          AND D2.event_distance
                                          BETWEEN 14.8 AND 17.3

                                     WHEN %s BETWEEN 17.4 AND 18.6
                                     THEN D1.event_distance BETWEEN
                                          17.4 AND 18.6
                                          AND D2.event_distance BETWEEN
                                          17.4 AND 18.6

                                     WHEN %s BETWEEN 19 AND 21.5
                                          THEN D1.event_distance BETWEEN
                                          19 AND 21.5
                                          AND D2.event_distance BETWEEN
                                          19 AND 21.5

                                     WHEN %s BETWEEN 21.6 AND 37
                                     THEN D1.event_distance BETWEEN 21.6 AND 37
                                     AND D2.event_distance BETWEEN 21.6 AND 37
                                     ELSE NULL
                                   END
                                 ORDER BY D1.runner_1, D1.distance_beaten;   

                         '''

        for k, fname in FILENAMES.items():
            file_path = f'/tmp/{fname}'
            try:
                CUR.execute(
                     SAME_EVENT_AGAINST_RUNNERS_IN_DB,
                    (RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RD, RD, RD, RD,
                     RD, RD, RD, RD, RD, RD, RD)
                    )

                rows = CUR.fetchall()

                #Write the query results to the CSV file
                with open(file_path, 'a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerows(rows)
            except psycopg2.Error as e:
                print(f"SQL error: {e}")


        # find when runners from current racecard
        # have won/lost against some other runner from RUNNERS table
        # but not in RUNNER_IDS(as we already have them from above)
        # in DIFFERENT events

        NOT_SAME_EVENT_AGAINST_RUNNERS_IN_DB = '''

                            SELECT D1.event_date, D1.event_location,
                                   D1.event_class, D1.event_distance,
                                   D1.event_going, D1.runner_1,
                                   D1.runner_2, D1.distance_beaten,
                                   D1.runner_comment,
                                   D2.event_date, D2.event_location,
                                   D2.event_class, D2.event_distance,
                                   D2.event_going, D2.runner_1,
                                   D2.runner_2, D2.distance_beaten,
                                   D2.runner_comment
                              FROM DISTANCES D1
                             INNER JOIN DISTANCES D2
                                ON D1.runner_2_id = D2.runner_2_id
                               AND D1.runner_id != D2.runner_id
                             WHERE D1.runner_id IN %s
                               AND D2.runner_id IN %s
                               AND D1.runner_2_id = ANY (SELECT runner_id
                                                           FROM RUNNERS
                                                          WHERE runner_id
                                                         NOT IN %s)
                               AND D2.runner_2_id = ANY (SELECT runner_id
                                                           FROM RUNNERS
                                                          WHERE runner_id
                                                         NOT IN %s)

                               AND D1.event_raceInstanceUID !=\
                                   D2.event_raceInstanceUID

                               AND CASE
                                     WHEN %s BETWEEN 4.8 AND 5.6
                                     THEN D1.event_distance BETWEEN 4.5 AND 5.6
                                     AND D2.event_distance BETWEEN 4.5 AND 5.6

                                     WHEN %s BETWEEN 5.8 AND 6.6
                                     THEN D1.event_distance BETWEEN 5.8 AND 6.6
                                     AND D2.event_distance BETWEEN 5.8 AND 6.6

                                     WHEN %s BETWEEN 6.8 AND 7.6
                                     THEN D1.event_distance BETWEEN 6.8 AND 7.6
                                     AND D2.event_distance BETWEEN 6.8 AND 7.6

                                     WHEN %s BETWEEN 7.8 AND 8.6
                                     THEN D1.event_distance BETWEEN 7.8 AND 8.6
                                     AND D2.event_distance BETWEEN 7.8 AND 8.6

                                     WHEN %s BETWEEN 8.8 AND 9.6
                                     THEN D1.event_distance BETWEEN
                                          8.8 AND 10.2
                                          AND D2.event_distance BETWEEN
                                          8.8 AND 10.2

                                     WHEN %s BETWEEN 10.8 AND 12.5
                                     THEN D1.event_distance BETWEEN
                                          10.8 AND 12.5
                                          AND D2.event_distance BETWEEN
                                          10.8 AND 12.5

                                     WHEN %s BETWEEN 12.8 AND 14.5
                                     THEN D1.event_distance BETWEEN
                                          12.8 AND 14.5
                                          AND D2.event_distance BETWEEN
                                          12.8 AND 14.5

                                     WHEN %s BETWEEN 14.8 AND 17.3
                                     THEN D1.event_distance BETWEEN
                                          14.8 AND 17.3
                                          AND D2.event_distance
                                          BETWEEN 14.8 AND 17.3

                                     WHEN %s BETWEEN 17.4 AND 18.6
                                     THEN D1.event_distance BETWEEN
                                          17.4 AND 18.6
                                          AND D2.event_distance BETWEEN
                                          17.4 AND 18.6

                                     WHEN %s BETWEEN 19 AND 21.5
                                          THEN D1.event_distance BETWEEN
                                          19 AND 21.5
                                          AND D2.event_distance BETWEEN
                                          19 AND 21.5

                                     WHEN %s BETWEEN 21.6 AND 37
                                     THEN D1.event_distance BETWEEN 21.6 AND 37
                                     AND D2.event_distance BETWEEN 21.6 AND 37
                                     ELSE NULL
                                   END
                                 ORDER BY D1.runner_1, D1.distance_beaten;   

                         '''

        for k, fname in FILENAMES.items():
            file_path = f'/tmp/{fname}'
            try:
                CUR.execute(
                     NOT_SAME_EVENT_AGAINST_RUNNERS_IN_DB,
                    (RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RUNNER_IDS, RD, RD, RD, RD,
                     RD, RD, RD, RD, RD, RD, RD)
                    )

                rows = CUR.fetchall()

                #Write the query results to the CSV file
                with open(file_path, 'a', newline='') as file:
                    writer = csv.writer(file)
                    writer.writerows(rows)
            except psycopg2.Error as e:
                print(f"SQL error: {e}")

    # BROWSER.quit()
    V += 1
    CUR.close()
    CON.close()
    # need to put browser.close() somewhere here or the number of firefox windwos/browsers will keep increasing 
    # and possibly crash the program
    # ps -e | grep "firefox"

    # to test this you need to fully go from 1 racecard to the next



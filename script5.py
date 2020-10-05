"""
Web scraping

"""

import configparser
import os
import stat
import re
import itertools
from fractions import Fraction
from selenium import webdriver
from unidecode import unidecode
import requests
from slugify import slugify
from lxml import html
import psycopg2

# selenium webdriver options

options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')
options.add_argument('--user-agent=Mozilla/5.0 '
                     '(Macintosh; Intel Mac OS X 10_15_4) AppleWebKit/537.36 '
                     '(KHTML, like Gecko) Chrome/83.0.4103.97 Safari/537.36')
options.add_argument('--Upgrade-Insecure-Requests=1')
options.add_argument('--Accept=text/html,application/xhtml+xml,'
                     'application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8, '
                     'application/signed-exchange;v=b3;q=0.9')
options.add_argument('Sec-Fetch-Site=same-origin')
options.add_argument('Sec-Fetch-Mode=Naviagate')
options.add_argument('Sec-Fetch-User=?1')
options.add_argument('Sec-Fetch-Dest=document')
options.add_argument('dnt=1')


config = configparser.ConfigParser()
config.read('config.ini')

base_url = f'{config["web"]["url"]}'


def scale_mile_furlong(distance):

    """
    6f to 6, 71/2f to 7.5
    1m2f to 10, 1m4f to 12
    3m1f to 25
    3m21/2f to 26.5

    """

    format_distance = str(distance).replace("f", "").replace("m", " ").strip()
    if len(format_distance) == 3:
        # 2m 1/2f, 3m1f
        unicode_to_ascii = unidecode(format_distance).split(" ")
        # use unidecode library to convert ascii to unicode
        # see testing scale_mile_furlong in jupyter notebook
        try:
            scale_distance = (
                int(unicode_to_ascii[0]) * 8
                + float(Fraction(unicode_to_ascii[1]))
                )
        except ValueError:
            scale_distance = (
                int(unicode_to_ascii[0]) * 8
                + float(Fraction(unicode_to_ascii[2]))
                )
    if len(format_distance) == 4:
        # 3m 41/2f, 2m 51/2f
        unicode_to_ascii = unidecode(format_distance).split(" ")
        u_split = unicode_to_ascii[:-1]
        scale_distance = (
            int(u_split[0]) * 8
            + int(u_split[1])
            + float(Fraction(u_split[2]))
            )
    if len(format_distance) == 1:
        # e.g 5f, 6f, 7f, 1m, 2m, 3m, 4m
        if format_distance in ('1', '2', '3', '4'):
            scale_distance = int(format_distance) * 8
        else:
            scale_distance = int(format_distance)
    if len(format_distance) == 2:
        # e.g 51/2f, 61/2f 71/2f
        scale_distance = float(sum(
            Fraction(y)
            for y in unidecode(format_distance).split()))
    return scale_distance


def get_links():

    """
    Get all relevant racecards from base_url

    """

    headers = {
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/84.0.4147.125 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,'
                  'application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8, '
                  'application/signed-exchange;v=b3;q=0.9',
        'Sec-Fetch-Site': 'none',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-User': '?1',
        'Sec-Fetch-Dest': 'document',
        'dnt': '1'
        }
    response = requests.get(f'{base_url}/racecards/', headers=headers)
    string_r = html.fromstring(response.content)
    links = list(string_r.iterlinks())
    all_racecards_list = [base_url + link[2] for link in links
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
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/84.0.4147.105 Safari/537.36',
        'X-Requested-With': 'XMLHttpRequest',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Dest': 'empty',
        'dnt': '1'
        }

    # headers to use for requests to /racecard_href and /results
    headers_racecard_href = {
        'Upgrade-Insecure-Requests': '1',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/84.0.4147.125 Safari/537.36',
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

        racecard_api_href = f'{base_url}/racecards/data/accordion/' \
                            f'{racecard_href.split("/")[7]}'

        try:
            response = requests.get(racecard_href,
                                    headers=headers_racecard_href)
            string_response = html.fromstring(response.content)
            racecard_distance = string_response.xpath(
                "//strong[contains(@class, 'RC-cardHeader__distance')]")[0]
            racecard_description = string_response.xpath(
                "//span[contains(@data-test-selector, "
                "'RC-header__raceInstanceTitle')]")[0]
            racecard_age_bracket = string_response.xpath(
                "//span[contains(@data-test-selector, 'RC-header__rpAges')]")
            age = racecard_age_bracket[0].text.strip()
            exclude = re.search("Maiden|Novice|Novices'|Juvenile|Nursery",
                                racecard_description.text)
            nh_flat = ["National Hunt Flat Race"]
            if nh_flat[0] not in racecard_description.text:
                if not exclude:
                    if not (age == re.match(r'^\((2yo|3yo)\)$', age)
                            or re.match(r'^\(3yo 0-\d{2,3}\)$', age)
                            ):
                        try:
                            api_response = requests.get(
                                racecard_api_href,
                                headers=headers_api_request)
                            api_string_response = html.fromstring(
                                api_response.content)
                            links = list(api_string_response.iterlinks())
                            lst = [f'/{link[2].split("/")[1]}/tab{link[2][8:]}'
                                   .split("#")[0]
                                   for link in links
                                   if re.search("race-id", link[2])]
                            seen = set()
                            form_links = [f'{base_url}{x}/form' for x in lst
                                          if not (x in seen or seen.add(x))]
                            names_of_runners = [{'name': y.split("/")[7],
                                                 'runner_id': y.split("/")[6]}
                                                for y in form_links]
                            insert_runner_into_db = '''
                                                    INSERT INTO RUNNERS
                                                    (runner, runner_id)
                                                    VALUES (%s, %s);
                                                    '''
                            data = (names_of_runners['name'],
                                    names_of_runners['runner_id'], )
                            cur.execute(insert_runner_into_db, data)
                            con.commit()
                        except:
                            print("Skipping, connection Error")

                        racecard_distance_text = scale_mile_furlong(
                            racecard_distance.text)
                        yield form_links
                        yield names_of_runners
                        yield racecard_distance_text
        except:
            print("Skipping, connection Error")


def get_rows_in_form_table(form_links):

    """
    Start building tuple using form data and
    DB check to see whether scraping is required or not

    """

    form_profile_headers = {
        'Accept': 'application/json, text/plain, */*',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                      'AppleWebKit/537.36 (KHTML, like Gecko) '
                      'Chrome/84.0.4147.125 Safari/537.36',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Dest': 'empty',
        'dnt': '1'
    }

    for form_link in form_links:
        form_line_list = []

        response = requests.get(form_link, headers=form_profile_headers)
        json_response = response.json()
        # don't know if this works yet
        if json_response['form'] and json_response['raceRecords']:
            dict_attributes = json_response['form']
            for attr in dict_attributes:
                # filter out 2yo form, void events, non-runners
                if not (dict_attributes[attr]['agesAllowedDesc'] == '2yo'
                        or dict_attributes[attr]['raceOutcomeCode'] == 'NR'
                        or dict_attributes[attr]['raceOutcomeCode'] == 'VOI'):
                    form_line = (
                        dict_attributes[attr]['raceInstanceUid'],
                        dict_attributes[attr]['raceDatetime'][0:10],
                        dict_attributes[attr]['courseStyleName'],
                        dict_attributes[attr]['raceDescription'],
                        dict_attributes[attr]['distanceFurlong'],
                        dict_attributes[attr]['goingTypeServicesDesc'],
                        dict_attributes[attr]['rpCloseUpComment']
                        )
                    # look to see if raceInstanceUid AND the runner
                    # are already in the distances database before
                    # doing more work

                    look_for_id = '''
                           SELECT id
                           FROM DISTANCES
                           WHERE EXISTS
                           (SELECT id FROM DISTANCES
                           WHERE
                           (event_raceInstanceUID = %s
                           AND runner_1_id = %s));
                           '''

                    cur.execute(look_for_id,
                                [dict_attributes[attr]['raceInstanceUid'],
                                 form_link.split("/")[6]])
                    # if formline exists then pass
                    if len(cur.fetchall()) > 1:
                        pass
                    else:
                        form_line_list.append(form_line)
            yield form_line_list




def get_result_hrefs_finishing_positions(form_links):

    """
    Build result href's and finishing positions from the same json_response as
    get_rows_in_form_table
    """
    browser = webdriver.Chrome(options=options)
    form_profile_headers = {
        'Accept': 'application/json, text/plain, */*',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/84.0.4147.125 Safari/537.36',
        'Sec-Fetch-Site': 'same-origin',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Dest': 'empty',
        'dnt': '1'
    }
    for form_link in form_links:
        href_and_pos_list = []
        response = requests.get(form_link, headers=form_profile_headers)
        json_response = response.json()
        dict_attributes = json_response['form']
        for attr in dict_attributes:
            if not (dict_attributes[attr]['agesAllowedDesc'] == '2yo'
                    or dict_attributes[attr]['raceOutcomeCode'] == 'NR'
                    or dict_attributes[attr]['raceOutcomeCode'] == 'VOI'
                    ):
                try:
                    href_and_pos = (
                        f'{base_url}/results/{dict_attributes[attr]["courseUid"]}'
                        f'/{slugify(dict_attributes[attr]["courseStyleName"])}'
                        f'/{dict_attributes[attr]["raceDatetime"][0:10]}'
                        f'/{dict_attributes[attr]["raceInstanceUid"]}',
                        int(f'{dict_attributes[attr]["raceOutcomeCode"]}')
                    )
                except ValueError:
                    browser.get(f'{base_url}/results/{dict_attributes[attr]["courseUid"]}'
                                f'/{slugify(dict_attributes[attr]["courseStyleName"])}'
                                f'/{dict_attributes[attr]["raceDatetime"][0:10]}'
                                f'/{dict_attributes[attr]["raceInstanceUid"]}')

                    # print(f'{base_url}/results/{dict_attributes[attr]["courseUid"]}'
                    #       f'/{slugify(dict_attributes[attr]["courseStyleName"])}'
                    #       f'/{dict_attributes[attr]["raceDatetime"][0:10]}'
                    #       f'/{dict_attributes[attr]["raceInstanceUid"]}')

                    runners_in_results = browser.find_elements_by_xpath(
                        "//a[contains(@class, 'rp-horseTable__horse__name')]"
                    )
                    
                    list_of_runners = []
                    for runner in runners_in_results:
                        slugify_runner_text = ((runner.text).rsplit(" ", 1)[0]).replace(" ", "-").replace("'", "").lower()
                        list_of_runners.append(slugify_runner_text)
                    print(list_of_runners)
                    for el in list_of_runners:
                        if el == form_link.split("/")[7]:
                            index_of_el = list_of_runners.index(form_link.split("/")[7]) + 1
                            print(index_of_el)

                    href_and_pos = (
                        f'{base_url}/results/{dict_attributes[attr]["courseUid"]}'
                        f'/{slugify(dict_attributes[attr]["courseStyleName"])}'
                        f'/{dict_attributes[attr]["raceDatetime"][0:10]}'
                        f'/{dict_attributes[attr]["raceInstanceUid"]}', index_of_el)

                nsql = '''
                       SELECT id
                       FROM DISTANCES
                       WHERE EXISTS
                       (SELECT id FROM DISTANCES
                       WHERE (event_raceInstanceUID = %s AND runner_1_id = %s));
                       '''
                
                cur.execute(nsql, [dict_attributes[attr]['raceInstanceUid'], form_link.split("/")[6]]) 
                if len(cur.fetchall()) > 1:
                    pass
                else:
                    href_and_pos_list.append(href_and_pos)
        yield href_and_pos_list


# def get_result_hrefs_finishing_positions(form_links):

#     """
#     Build result href's and finishing positions from the same json_response as
#     get_rows_in_form_table

#     """
#     browser = webdriver.Chrome(options=options)
#     form_profile_headers = {
#         'Accept': 'application/json, text/plain, */*',
#         'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
#                       'AppleWebKit/537.36 (KHTML, like Gecko) '
#                       'Chrome/84.0.4147.125 Safari/537.36',
#         'Sec-Fetch-Site': 'same-origin',
#         'Sec-Fetch-Mode': 'cors',
#         'Sec-Fetch-Dest': 'empty',
#         'dnt': '1'
#     }
#     for form_link in form_links:
#         href_and_pos_list = []
#         response = requests.get(form_link, headers=form_profile_headers)
#         json_response = response.json()
#         dict_attributes = json_response['form']
#         for attr in dict_attributes:
#             if not (dict_attributes[attr]['agesAllowedDesc'] == '2yo'
#                     or dict_attributes[attr]['raceOutcomeCode'] == 'NR'
#                     or dict_attributes[attr]['raceOutcomeCode'] == 'VOI'
#                     ):
#                 try:
#                     href_and_pos = (
#                         f'{base_url}/results '
#                         f'/{dict_attributes[attr]["courseUid"]} '
#                         f'/{slugify(dict_attributes[attr]["courseStyleName"])} '
#                         f'/{dict_attributes[attr]["raceDatetime"][0:10]} '
#                         f'/{dict_attributes[attr]["raceInstanceUid"]} ',
#                         int(f'{dict_attributes[attr]["raceOutcomeCode"]}')
#                     )
#                 except ValueError:
#                     browser.get(f'{base_url}/results/{dict_attributes[attr]["courseUid"]}'
#                                 f'/{slugify(dict_attributes[attr]["courseStyleName"])}'
#                                 f'/{dict_attributes[attr]["raceDatetime"][0:10]}'
#                                 f'/{dict_attributes[attr]["raceInstanceUid"]}')
                
#                     runners_in_results = browser.find_elements_by_xpath(
#                         "//a[contains(@class, 'rp-horseTable__horse__name')]"
#                     )

#                     list_of_runners = []
#                     for runner in runners_in_results:
#                         slugify_runner_text = (
#                             (runner.text).rsplit(" ", 1)[0]) \
#                             .replace(" ", "-").replace("'", "")\
#                             .lower()
#                         list_of_runners.append(slugify_runner_text)
#                     print(list_of_runners)
#                     for el in list_of_runners:
#                         if el == form_link.split("/")[7]:
#                             index_of_el = list_of_runners.index(
#                                 form_link.split("/")[7]) + 1
#                             print(index_of_el)

#                     href_and_pos = (
#                         f'{base_url}/results '
#                         f'/{dict_attributes[attr]["courseUid"]} '
#                         f'/{slugify(dict_attributes[attr]["courseStyleName"])} '
#                         f'/{dict_attributes[attr]["raceDatetime"][0:10]} '
#                         f'/{dict_attributes[attr]["raceInstanceUid"]} ',
#                         index_of_el)
#                 nsql = '''
#                        SELECT id
#                          FROM DISTANCES
#                         WHERE EXISTS
#                               (SELECT id FROM DISTANCES
#                                 WHERE (event_raceInstanceUID = %s
#                                   AND runner_1_id = %s));
#                        '''

#                 cur.execute(nsql,
#                             [dict_attributes[attr]['raceInstanceUid'],
#                              form_link.split("/")[6]])
#                 if len(cur.fetchall()) > 1:
#                     pass
#                 else:
#                     href_and_pos_list.append(href_and_pos)
#         yield href_and_pos_list


# Now on results page

def find_distances_between_runners(href_and_pos_list, names_of_runners):

    browser = webdriver.Chrome(options=options)
    j = 0
    while len(href_and_pos_list) > j:
        browser.get(href_and_pos_list[j][0])
        runners_in_results_href = browser.find_elements_by_xpath(
            "//a[contains(@class, 'rp-horseTable__horse__name')]"
            )
        distance_beaten = browser.find_elements_by_xpath(
            "//span[contains(@class, 'rp-horseTable__pos__length')]"
            )
        result_runners = []
        final_distances_beaten = []
        final_distances_beaten_decimal = []
        for runner in runners_in_results_href:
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
    browser.close()


def take(n, iterable):
    "Return first n items of the iterable as a list"
    return list(itertools.islice(iterable, n))


if __name__ == "__main__":

    filenames = {'tb': 'table.csv', 'tb1': 'table1.csv',
                 'tb2': 'table2.csv', 'tb3': 'table3.csv'}
    cwd = os.getcwd()
    for k, fname in filenames.items():
        try:
            with open(os.open(fname, os.O_CREAT | os.O_RDWR), 'r') as k:
                os.chmod(f'{cwd}/{fname}',
                         stat.S_IWOTH | stat.S_IRWXU)
        except FileNotFoundError:
            with open(os.open(fname, os.O_CREAT | os.O_RDWR), 'w') as k:
                os.chmod('{cwd}/{fname}',
                         stat.S_IWOTH | stat.S_IRWXU)


    con = psycopg2.connect(
        f'dbname={config["db"]["dbname"]} '
        f'user={config["db"]["user"]} '
        f'password={config["db"]["password"]}'
        )

    cur = con.cursor()

    runners_sql = '''DROP TABLE IF EXISTS RUNNERS;
    CREATE TABLE RUNNERS(
    id SERIAL PRIMARY KEY,
    runner VARCHAR(50),
    runner_id INT
    )
    '''
    cur.execute(runners_sql)
    con.commit()

    distances_sql = '''DROP TABLE IF EXISTS DISTANCES;
    CREATE TABLE DISTANCES(
    id SERIAL PRIMARY KEY,
    event_raceInstanceUID INT,
    event_date DATE,
    event_location TEXT,
    event_class TEXT,
    event_distance REAL,
    event_going TEXT,
    runner_1_id INT,
    runner_1 TEXT,
    runner_2 TEXT,
    runner_2_id INT,
    distance_beaten REAL,
    runner_comment TEXT
    )
    '''

    cur.execute(distances_sql)
    con.commit()
    A = get_links()
    B = next(A)  # List of racecards
    LENB = len(B)  # Number of racecards
    C = process_links(B)
    V = 0
    # Do this process number of racecards times
    while V < LENB:
        D = next(C)  # form profile hrefs
        LEND = len(D)
        Y = next(C)  # names_of_runners
        RD = next(C)  # racecard_distance_text
        print(RD)
        BERT = 0
        GR1 = get_rows_in_form_table(D)
        BB = get_result_hrefs_finishing_positions(D)
        while LEND > BERT:
            GR2 = next(GR1)
            GRH = next(BB)
            FACTOR = len(GRH)
            FF = find_distances_between_runners(GRH, Y[BERT]['name'])
            COUNTER = 0
            L = 0
            # use counter < 1 to take only one form line
            # to get to the end of the while loop quicker
            while COUNTER < FACTOR:
                M = take(2, FF)
                d = 0
                z = 0
                while d <= len(M[0]) - 1:
                    cnt = len([i for i in M[1] if i < -5000])
                    try:
                        r = int(GRH[L][1]) - 1
                    # deal with PU, UR, DSQ etc
                    except ValueError:
                        r = 5000

                    # don't know if this works yet
                    get_runner_2_id = '''
                                      SELECT runner_id
                                      FROM RUNNERS
                                      WHERE runner = %s
                                      '''
                    member_of_result_runners = (M[0][d], )

                    runner2id = cur.execute(get_runner_2_id,
                                            member_of_result_runners)
                    common_data = (
                        GR2[L][0],
                        GR2[L][1],
                        GR2[L][2],
                        GR2[L][3],
                        GR2[L][4],
                        GR2[L][5],
                        Y[BERT]['runner_id'],
                        Y[BERT]['name'],
                        M[0][d],
                        runner2id
                        )

                    # if the runner finished first

                    if GRH[0][1] == 1:
                        sum_of_distances = sum(M[1][:z+1])
                        names_and_distance_between_runners_tuple = (
                            *common_data,
                            str(sum_of_distances),
                            GR2[L][6]
                        )
                    # if the runner did not finish first
                    if GRH[0][1] != 1:
                        if r == 5000:
                            names_and_distance_between_runners_tuple = (
                                *common_data,
                                cnt,
                                GR2[L][6]
                            )
                        if r != 5000:
                            if z < r:
                                distances_up = M[1][z:r]
                                names_and_distance_between_runners_tuple = (
                                    *common_data,
                                    str(-sum(distances_up)),
                                    GR2[L][6]
                                )
                            if z == r:
                                sum_of_distances = M[1][r]
                                names_and_distance_between_runners_tuple = (
                                    *common_data,
                                    str(sum_of_distances),
                                    GR2[L][6]
                                )
                            if z > r:
                                distances_down = M[1][r:z+1]
                                names_and_distance_between_runners_tuple = (
                                    *common_data,
                                    str(sum(distances_down)),
                                    GR2[L][6]
                                )
                    cnt += 1
                    d += 1
                    z += 1
                    print(names_and_distance_between_runners_tuple)
                    insert_sql = '''
                                 INSERT INTO DISTANCES(
                                 event_raceInstanceUID,
                                 event_date, event_location,
                                 event_class, event_distance,
                                 event_going, runner_1_id, runner_1,
                                 runner_2, runner_2_id,
                                 distance_beaten,
                                 runner_comment)
                                 VALUES (
                                 %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s
                                 );
                                 '''
                    cur.execute(
                        insert_sql,
                        names_and_distance_between_runners_tuple
                        )
                    con.commit()
                L += 1
                COUNTER += 1
            BERT += 1
        nor = [x['name'] for x in Y]

        # needed to create variable command as quick fix
        # for error in sql statement

        cwd = os.getcwd()
        command = f'cat >> {cwd}'
        commands = [f'cat >> {cwd}/{fname}' for k, fname in filenames.items()]

        # comparing distances beaten between runners :
        # E.G runner A beat runner B and runner E also beat runner B
        # where runner B is in the distances table and runner A and E
        # are in nor

        # which pair of runners in nor have lost to another, fixed runner
        # from the runners table

        common_runners_lose = '''

                        COPY(
                            SELECT * FROM DISTANCES D1
                             INNER JOIN DISTANCES D2
                                ON D1.runner_2_id = D2.runner_2_id
                               AND D1.event_raceInstanceUID =\
                                   D2.event_raceInstanceUID
                               AND D1.runner_1 != D2.runner_1
                             WHERE D1.runner_1 = ANY (%s)
                               AND D2.runner_1 = ANY (%s)
                               AND D1.event_distance BETWEEN %s - 2 AND %s + 2
                               AND D2.event_distance BETWEEN %s - 2 AND %s + 2
                               )
                        TO PROGRAM %s DELIMITER ',' CSV HEADER;


                         '''
        cur.execute(
            common_runners_lose,
            (nor, nor, RD, RD, RD, RD, commands[0])
            )

#         common_runners_lose = '''

#                         COPY(
#                             SELECT IF(D1.runner_2_id = D2.runner_2_id AND D1.event_raceInstanceUID = D2.event_raceInstanceUID,
#                                       (SELECT * FROM DISTANCES D1
#                                        INNER JOIN DISTANCES D2
#                                           ON
#                                           D1.runner_1 != D2.runner_1
#                                        WHERE D1.runner_1 = ANY (%s)
#                                          AND D2.runner_1 = ANY (%s)
#                                          AND D1.event_distance BETWEEN %s - 2 AND %s + 2
#                                          AND D2.event_distance BETWEEN %s - 2 AND %s + 2) lol,

#                                       (SELECT * FROM DISTANCES D1
#                                        INNER JOIN DISTANCES D2
#                                           ON
#                                           D1.runner_2 != D2.runner_2
#                                        WHERE D1.runner_2 = ANY (%s)
#                                          AND D2.runner_2 = ANY (%s)
#                                          AND D1.event_distance BETWEEN %s - 2 AND %s + 2
#                                          AND D2.event_distance BETWEEN %s - 2 AND %s + 2) lmao)
#                                )
#                         TO PROGRAM %s DELIMITER ',' CSV HEADER;

#                          '''
                         
        # common_runners_lose = '''

        #                 COPY(
        #                     SELECT *,
        #                       CASE
        #                           WHEN D1.runner_2_id = D2.runner_2_id
        #                           AND D1.event_raceInstanceUID = D2.event_raceInstanceUID
        #                           THEN
        #                           (SELECT * FROM DISTANCES D1 INNER JOIN DISTANCES D2
        #                            ON D1.runner_1 != D2.runner_1
        #                            WHERE D1.event_distance BETWEEN %s - 2 AND %s + 2
        #                            AND D2.event_distance BETWEEN %s - 2 AND %s + 2) tbl1

                              
        #                           WHEN D1.runner_1_id = D2.runner_1_id
        #                           AND D1.event_raceInstanceUID = D2.event_raceInstanceUID
        #                           THEN
        #                           (SELECT * FROM DISTANCES D1 INNER JOIN DISTANCES D2
        #                            ON D1.runner_2 != D2.runner_2
        #                            WHERE D1.event_distance BETWEEN %s - 2 AND %s + 2
        #                            AND D2.event_distance BETWEEN %s - 2 AND %s + 2) tbl2
        #                     FROM DISTANCES D1 INNER JOIN DISTANCES D2 
                            
        #                        )
        #                 TO PROGRAM %s DELIMITER ',' CSV HEADER;

        #                  '''
        # which pair of runners in nor have beaten another, fixed runner
        # from the runners table

        common_runners_win = '''

                        COPY(
                            SELECT * FROM DISTANCES D1
                             INNER JOIN DISTANCES D2
                                ON D1.runner_1_id = D2.runner_1_id
                               AND D1.event_raceInstanceUID =\
                                   D2.event_raceInstanceUID
                               AND D1.runner_2 != D2.runner_2
                             WHERE D1.runner_2 = ANY (%s)
                               AND D2.runner_2 = ANY (%s)
                               AND D1.event_distance BETWEEN %s - 2 AND %s + 2
                               AND D2.event_distance BETWEEN %s - 2 AND %s + 2
                               )
                        TO PROGRAM %s DELIMITER ',' CSV HEADER;

                         '''

        cur.execute(
            common_runners_win,
            (nor, nor, RD, RD, RD, RD, commands[2])
            )

    V += 1
    cur.close()
    con.close()


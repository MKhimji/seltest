"""
Web scraping rp.com.

"""


import re
import itertools
from fractions import Fraction
from selenium import webdriver
from unidecode import unidecode
import requests
from slugify import slugify
from lxml import html
import psycopg2

options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')


def connect_to_db():
    
    con = psycopg2.connect("dbname=horse user=muhammad password='huntern1'")
    cur = con.cursor()
    cur.execute("DROP TABLE IF EXISTS DISTANCES")

    sql = '''CREATE TABLE DISTANCES(
        id INTEGER PRIMARY KEY,
        event_date VARCHAR(50), 
        event_location VARCHAR(50),
        event_class VARCHAR(20),
        event_distance REAL,
        runner_1 VARCHAR(50), 
        runner_2 VARCHAR(50), 
        distance_beaten REAL,
        event_going VARCHAR(30), 
        runner_comment VARCHAR(1000)
        );
        INSERT INTO DISTANCES VALUES
        (1, '2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'magic-lily', '1.75', 'Gd', 'ssgrgreh'),
        (2,'2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'spotify', '3.25', 'Gd', 'settled rear, smooth progress 2f out, led 1f out, ran on wel'),
        (3, '2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'dream-castle', '5.75', 'Gd', 'settled rear, smooth progress 2f out, led 1f out, ran on'),
        (4, '2020-03-07', 'Meydan', 'G1', 9, 'barney-roy', 'masaarr', '15.5', 'Gd', 'settled rear, smooth progress 2f out, le'),
        (5, '2020-01-30', 'Meydan', 'G2', 9, 'barney-roy', 'mountain-hunter', '8.5', 'Gd', 'mid-division'),
        (6, '2019-06-18', 'Ascot', '1G1', 8, 'magic-lily', 'spotify', '-4.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
        (7, '2019-06-18', 'Ascot', '1G1', 8, 'magic-lily', 'one-master', '10.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
        (8, '2019-06-18', 'Ascot', '1G1', 8, 'spotify', 'barney-roy', '6.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
        (9, '2019-06-18', 'Ascot', '1G1', 8, 'spotify', 'one-master', '-4.0', 'Gd', 'sweating; edgy; midfield, driven ov'),
        (10, '2019-06-18', 'Ascot', '1G1', 8, 'barney-roy', 'one-master', '2.0', 'Gd', 'k; edgy; midfield, driven ov'),
        (11, '2020-01-30', 'Meydan', 'G2', 9, 'masaarr', 'mountain-hunter', '0.0', 'Gd', 'lol'),
        (12, '2020-01-30', 'Meydan', 'G2', 9, 'spotify', 'magic-lily', '0.0', 'Gd', 'lol'),
        (13, '2020-01-30', 'Meydan', 'G2', 9, 'spotify', 'magic-lily', '-4.0', 'GdF', 'hahah'),
        (14, '2020-01-30', 'Meydan', 'G3', 10, 'spotify', 'magic-lily', '-10.0', 'sft', 'LMFAO'),
        (15, '2019-03-18', 'Ascot', 'Hc', 10, 'spotify', 'barney-roy', '-11.0', 'Hy', 'lel; lol; lmfao, driven ov'),
        (16, '2019-04-07', 'Ascot', 'G2', 7, 'magic-lily', 'barney-roy', '3.75', 'Gd', 'RPFP'),
        (17, '2018-12-23', 'Hamilton', 'Hc', 8, 'magic-lily', 'barney-roy', '-9.00', 'Sft', 'driven'),
        (18, '2017-11-18', 'York', 'G3', 8, 'barney-roy', 'one-master', '-2.0', 'Gd', 'dodgy; lost on purpose')

        '''
        
    cur.execute(sql)
    print("The number of events: ", cur.rowcount)

    # Find distances between two rivals in question 

    between_runners_sql = '''
           SELECT D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2, 
           D1.distance_beaten, D1.event_going, D1.runner_comment 
           FROM DISTANCES D1 WHERE (D1.runner_1 = 'barney-roy' AND D1.runner_2 = 'magic-lily') OR
           (D1.runner_1 = 'magic-lily' AND D1.runner_2 = 'barney-roy');

           '''
    # Find distances between common runners but not between each other
    # Common runners appearing in index 6

    common_runners_sql = '''  
           SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2, 
           D1.distance_beaten, D1.event_going, D1.runner_comment, D2.id, D2.event_date, D2.event_location, D2.event_class, 
           D2.event_distance, D2.runner_1, D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment 
           FROM DISTANCES D1 
           INNER JOIN DISTANCES D2 ON D1.runner_2 = D2.runner_2 AND 
           D1.runner_1 = 'barney-roy' AND D2.runner_1 = 'magic-lily' AND
           D1.event_date != D2.event_date

           '''

    common_runners_sql = '''  
           SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2, 
           D1.distance_beaten, D1.event_going, D1.runner_comment, D2.id, D2.event_date, D2.event_location, D2.event_class, 
           D2.event_distance, D2.runner_1, D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment 
           FROM DISTANCES D1 
           INNER JOIN DISTANCES D2 ON D1.runner_2 = D2.runner_2 AND 
           D1.runner_1 = 'barney-roy' AND D2.runner_1 = 'magic-lily'
           AND D1.event_date != D2.event_date;

           '''
    # Same as above but common runners appear in index 5

    common_runners_sql_2 = '''  
            SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, D1.event_distance, D1.runner_1, D1.runner_2, 
            D1.distance_beaten, D1.event_going, D1.runner_comment, D2.id, D2.event_date, D2.event_location, D2.event_class, 
            D2.event_distance, D2.runner_1, D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment 
            FROM DISTANCES D1 
            INNER JOIN DISTANCES D2 ON D1.runner_1 = D2.runner_1 AND 
            D1.runner_2 = 'barney-roy' AND D2.runner_2 = 'magic-lily';

            '''

    cur.execute(between_runners_sql)
    row = cur.fetchmany()
    while row:
        for i in row:           
            print(i)
        row = cur.fetchmany()

    cur.execute(common_runners_sql)
    row = cur.fetchmany()
    while row:
        for i in row:           
            print(i)
        row = cur.fetchmany()

    cur.execute(common_runners_sql_2)
    row = cur.fetchmany()
    while row:
        for i in row:           
            print(i)
        row = cur.fetchmany()
 
    cur.close()
    con.close()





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



def smf(distance):

    """
    6f to 6, 71/2f to 7.5
    1m2f to 10, 1m4f to 12
    3m1f to 25
    3m21/2f to 26.5

    """

    format_distance = str(distance).replace("f", "").replace("m", " ").strip()
    if len(format_distance) == 3:
        unicode_to_ascii = unidecode(format_distance).split(" ")
        u.split = unicode_to_ascii[:-1]
        scale_distance = int(u_split[0]) * 8 + int(u_split[1])
    if len(format_distance) == 4:
    # unidecode for distances with fractions, e.g. 3m41/2 furlong
    # allows us to turn the 1/2 from racecard_distance_text(as unicode)
    # into 1/2 (ascii) so we can then convert it to float
        unicode_to_ascii = unidecode(format_distance).split(" ")
        u_split = unicode_to_ascii[:-1]
        scale_distance = int(u_split[0]) * 8 + int(u_split[1]) + float(Fraction(u_split[2]))
    if len(format_distance) == 1:
        if (format_distance == '1') or (format_distance == '2') or \
           (format_distance == '3') or (format_distance == '4'):
            scale_distance = int(format_distance) * 8
        else:
            scale_distance = int(format_distance)
    if len(format_distance) == 2:
            # e.g 7 1/2f lingfield 
            scale_distance = float(sum(Fraction(y) for y in unidecode(format_distance).split()))
    return scale_distance


def get_links():

    """
    Get all relevant racecards from rp.com

    """

    base_url = 'https://www.racingpost.com'
    response = requests.get('https://www.racingpost.com/racecards/big-race-entries')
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

    base_url = 'https://www.racingpost.com'
    for racecard_href in racecards:
        racecard_api_href = f'{base_url}/racecards/data/accordion/' \
                            f'{racecard_href.split("/")[7]}'
        api_response = requests.get(racecard_api_href)
        response = requests.get(racecard_href)
        api_string_response = html.fromstring(api_response.content)
        string_response = html.fromstring(response.content)
        links = list(api_string_response.iterlinks())
        lst = [f'/{link[2].split("/")[1]}/tab{link[2][8:]}'.split("#")[0] 
               for link in links if re.search("race-id", link[2])]
        seen = set()
        form_links = [f'{base_url}{x}/form' for x in lst if not (x in seen or seen.add(x))]
        names_of_runners = [{'name': y.split("/")[7], 'runner_id': y.split("/")[6]} for y in form_links]
        racecard_distance = string_response.xpath(
            "//strong[contains(@class, 'RC-cardHeader__distance')]")[0]
        # yield racecard_distance.text

        racecard_description = string_response.xpath(
            "//span[contains(@data-test-selector, 'RC-header__raceInstanceTitle')]")[0]
        racecard_age_bracket = string_response.xpath(
            "//span[contains(@data-test-selector, 'RC-header__rpAges')]")
        age = racecard_age_bracket[0].text.strip()
        novice = re.search("Novice", racecard_description.text)
        novices = re.search("Novices'", racecard_description.text)
        maidens = re.search("Maiden", racecard_description.text)
        juveniles = re.search("Juvenile", racecard_description.text)
        nh_flat = ["National Hunt Flat Race"]
        if nh_flat[0] not in racecard_description.text:
            if not (novice or novices or maidens or juveniles):
                if not (age == '(3yo)' or age == '(2yo)'):
                    # will need racecard_distance_text when deciding which records to return
                    racecard_distance_text = smf(racecard_distance.text)
                    yield form_links
                    yield names_of_runners
                    yield racecard_distance_text




def get_rows_in_form_table(form_links):

    """
    Start building tuple using form data and 
    DB check to see whether scraping is required or not

    """

    for form_link in form_links:
        form_line_list = []
        response = requests.get(form_link)
        json_response = response.json()
        dict_attributes = json_response['form']
        for attr in dict_attributes:
            if not (dict_attributes[attr]['agesAllowedDesc'] == '2yo'
                    or dict_attributes[attr]['raceOutcomeCode'] == 'NR'):
                form_line = (
                    dict_attributes[attr]['raceInstanceUid'],
                    dict_attributes[attr]['raceDatetime'][0:10],
                    dict_attributes[attr]['courseStyleName'],
                    dict_attributes[attr]['raceDescription'],
                    dict_attributes[attr]['distanceFurlong'],
                    dict_attributes[attr]['goingTypeServicesDesc'],
                    dict_attributes[attr]['rpCloseUpComment']
                    )

                con = psycopg2.connect("dbname=horse user=muhammad password='huntern1'")
                cur = con.cursor()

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
                    form_line_list.append(form_line)
        yield form_line_list


def get_result_hrefs_finishing_positions(form_links):

    """
    Build result href's and finishing positions from the same json_response as
    get_rows_in_form_table

    """

    base_url = 'https://www.racingpost.com'
    for form_link in form_links:
        href_and_pos_list = []
        response = requests.get(form_link)
        json_response = response.json()
        dict_attributes = json_response['form']
        for attr in dict_attributes:
            if not (dict_attributes[attr]['agesAllowedDesc'] == '2yo'
                    or dict_attributes[attr]['raceOutcomeCode'] == 'NR'):
                href_and_pos = (
                        f'{base_url}/results/{dict_attributes[attr]["courseUid"]}' \
                        f'/{slugify(dict_attributes[attr]["courseStyleName"])}' \
                        f'/{dict_attributes[attr]["raceDatetime"][0:10]}' \
                        f'/{dict_attributes[attr]["raceInstanceUid"]}', f'{dict_attributes[attr]["raceOutcomeCode"]}'
                        )

                con = psycopg2.connect("dbname=horse user=muhammad password='huntern1'")
                cur = con.cursor()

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
            slugify_runner_text = slugify((runner.text).rsplit(" ", 1)[0])
            if slugify_runner_text != names_of_runners:
                result_runners.append(slugify_runner_text)
        yield result_runners
        distances_beaten = [distance.text for distance in distance_beaten]

        for final_distance in distances_beaten:
            final_isolated_distance = final_distance.split("[")[0]
            final_isolated_distance_no_whitespace = \
            final_isolated_distance.strip()
            final_distances_beaten.append(final_isolated_distance_no_whitespace)

        final_distances_beaten[:] = [('0' if x == 'nk' or x == 'hd' or x == 'sh'\
                                     or x == 'nse' or x == 'shd' or x == 'dist'\
                                     or x == 'dht' or x == 'snk' else ('5000' if x == '' else x))
                                     for x in final_distances_beaten]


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

    con = psycopg2.connect("dbname=horse user=muhammad password='huntern1'")
    cur = con.cursor()

    sql = '''DROP TABLE IF EXISTS DISTANCES;
    CREATE TABLE DISTANCES(
    id SERIAL PRIMARY KEY,
    event_raceInstanceUID INT,
    event_date DATE, 
    event_location VARCHAR(50),
    event_class VARCHAR(20),
    event_distance REAL,
    runner_1_id VARCHAR(50),
    runner_1 VARCHAR(50), 
    runner_2 VARCHAR(50), 
    distance_beaten REAL,
    event_going VARCHAR(30), 
    runner_comment VARCHAR(1000)
    );
    ''' 
    cur.execute(sql)
    con.commit()
    A = get_links()
    B = next(A) # List of racecards
    LENB = len(B) #Number of racecards
    C = process_links(B)
    V = 0
    # Do this process number of racecards times
    while V < LENB:
        D = next(C) #form profile hrefs
        LEND = len(D)
        Y = next(C) #names_of_runners
        RD = next(C) 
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
                    # if the runner finished 1st
                    if GRH[0][1] == 1:
                        sum_of_distances = sum(M[1][:z+1])
                        names_and_distance_between_runners_tuple = (
                            GR2[L][0],
                            GR2[L][1],
                            GR2[L][2],
                            GR2[L][3],
                            GR2[L][4],
                            Y[BERT]['runner_id'],
                            Y[BERT]['name'],
                            M[0][d],
                            str(sum_of_distances),
                            GR2[L][5],
                            GR2[L][6]
                        )
                    # if the runner did not finish first
                    if GRH[0][1] != 1:
                        if r == 5000:
                            names_and_distance_between_runners_tuple = (
                                GR2[L][0],
                                GR2[L][1],
                                GR2[L][2],
                                GR2[L][3],
                                GR2[L][4],
                                Y[BERT]['runner_id'],
                                Y[BERT]['name'],
                                M[0][d],
                                cnt,
                                GR2[L][5],
                                GR2[L][6]
                            )
                        if r != 5000:
                            if z < r:
                                distances_up = M[1][z:r]
                                names_and_distance_between_runners_tuple = (
                                    GR2[L][0],
                                    GR2[L][1],
                                    GR2[L][2],
                                    GR2[L][3],
                                    GR2[L][4],
                                    Y[BERT]['runner_id'],
                                    Y[BERT]['name'],
                                    M[0][d],
                                    str(-sum(distances_up)),
                                    GR2[L][5],
                                    GR2[L][6]
                                )
                            if z == r:
                                sum_of_distances = M[1][r]
                                names_and_distance_between_runners_tuple = (
                                    GR2[L][0],
                                    GR2[L][1],
                                    GR2[L][2],
                                    GR2[L][3],
                                    GR2[L][4],
                                    Y[BERT]['runner_id'],
                                    Y[BERT]['name'],
                                    M[0][d],
                                    str(sum_of_distances),
                                    GR2[L][5],
                                    GR2[L][6]
                                )
                            if z > r:
                                distances_down = M[1][r:z+1]
                                names_and_distance_between_runners_tuple = (
                                    GR2[L][0],
                                    GR2[L][1],
                                    GR2[L][2],
                                    GR2[L][3],
                                    GR2[L][4],
                                    Y[BERT]['runner_id'],
                                    Y[BERT]['name'],
                                    M[0][d],
                                    str(sum(distances_down)),
                                    GR2[L][5],
                                    GR2[L][6]
                                )
                    cnt += 1
                    d += 1
                    z += 1
                    # print(names_and_distance_between_runners_tuple)
                    isql = '''
                           INSERT INTO DISTANCES(event_raceInstanceUID, event_date, event_location, 
                           event_class, event_distance, runner_1_id,
                           runner_1, runner_2, distance_beaten, 
                           event_going, runner_comment)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
                           '''
                    cur.execute(isql, names_and_distance_between_runners_tuple)
                    con.commit()
                L += 1
                COUNTER += 1

                nor = [x['name'] for x in Y]
                common_runners =  '''
                                  COPY
                                  (SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, 
                                  D1.event_distance, D1.runner_1, D1.runner_2, D1.distance_beaten, 
                                  D1.event_going, D1.runner_comment, D2.id, D2.event_date,
                                  D2.event_location, D2.event_class, D2.event_distance, D2.runner_1, 
                                  D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment
                                  FROM DISTANCES D1
                                  INNER JOIN DISTANCES D2 ON D1.runner_2 = D2.runner_2 
                                  WHERE D1.runner_1 = %s AND D2.runner_1 = ANY (%s)
                                  AND D1.event_date != D2.event_date 
                                  AND (D1.event_distance = %s AND D2.event_distance = %s))
                                  TO PROGRAM 'cat >>/home/muhammad/script/seltest/table.csv' DELIMITER ',' CSV HEADER

                                  '''

                cur.execute(common_runners, (Y[BERT]['name'], nor, RD, RD))

                # common_runners_2 =  '''
                #                   COPY
                #                   (SELECT D1.id, D1.event_date, D1.event_location, D1.event_class, 
                #                   D1.event_distance, D1.runner_1, D1.runner_2, D1.distance_beaten, 
                #                   D1.event_going, D1.runner_comment, D2.id, D2.event_date,
                #                   D2.event_location, D2.event_class, D2.event_distance, D2.runner_1, 
                #                   D2.runner_2, D2.distance_beaten, D2.event_going, D2.runner_comment
                #                   FROM DISTANCES D1
                #                   INNER JOIN DISTANCES D2 ON D1.runner_1 = D2.runner_1 
                #                   WHERE D1.runner_2 = %s AND D2.runner_2 = ANY (%s)
                #                   AND D1.event_date != D2.event_date)
                #                   TO PROGRAM 'cat >>/home/muhammad/script/seltest/table1.csv' DELIMITER ',' CSV HEADER
                #                   '''

                                 
                # cur.execute(common_runners_2, (Y[BERT]['name'], nor))
            BERT += 1
    V += 1
    cur.close()
    con.close()

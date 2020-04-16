"""
Web scraping rp.com.
"""

import itertools
import re
import requests
from slugify import slugify
from lxml import html
import psycopg2
from fractions import Fraction
from unidecode import unidecode
from selenium import webdriver
options = webdriver.ChromeOptions()
options.add_argument('--headless')
options.add_argument('--no-sandbox')
options.add_argument('--disable-dev-shm-usage')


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

    base_url = 'https://www.racingpost.com'
    response = requests.get('https://www.racingpost.com/racecards/big-race-entries')
    string_r = html.fromstring(response.content)
    links = list(string_r.iterlinks())
    all_racecards_list = [base_url + link[2] for link in links if re.search(r'\d{4}-\d{2}-\d{2}/\d{6,9}', link[2])]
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
    base_url = 'https://www.racingpost.com'
    for racecard_href in racecards:
        racecard_api_href = 'https://www.racingpost.com/racecards/data/accordion/' \
        + racecard_href.split("/")[7]
        api_response = requests.get(racecard_api_href)
        response = requests.get(racecard_href)
        api_string_response = html.fromstring(api_response.content)
        string_response = html.fromstring(response.content)
        links = list(api_string_response.iterlinks())
        lst = [("/" + link[2].split("/")[1] + "/tab" + link[2][8:]).split('#')[0] +
               '/form' for link in links if re.search("race-id", link[2])]
        seen = set()
        form_links = [base_url + x for x in lst if not (x in seen or seen.add(x))]
        names_of_runners = [y.split("/")[7] for y in form_links]


        racecard_distance = string_response.xpath(
            "//strong[contains(@class, 'RC-cardHeader__distance')]")[0]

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
                    racecard_distance_text = scale_mile_furlong(racecard_distance.text)
                    yield form_links
                    yield names_of_runners


def get_rows_in_form_table(form_links):

    """
    Put together form line using request to
    /profile/tab/runner/ instead of /profile/runner/

    """

    for form_link in form_links:
        response = requests.get(form_link)
        json_response = response.json()
        dict_attributes = json_response['form']
        for attr in dict_attributes:
            form_line = (
                dict_attributes[attr]['raceDatetime'][0:10],
                dict_attributes[attr]['courseStyleName'],
                dict_attributes[attr]['raceDescription'],
                dict_attributes[attr]['distanceFurlong'],
                dict_attributes[attr]['goingTypeServicesDesc'],
                dict_attributes[attr]['rpCloseUpComment']
                )
            yield form_line


def get_result_hrefs_finishing_positions(form_links):

    """
    Build result href's and finishing positions from the same json_response as
    get_rows_in_form_table

    """


    base_url = 'https://www.racingpost.com'
    for form_link in form_links:
        response = requests.get(form_link)
        json_response = response.json()
        dict_attributes = json_response['form']
        for attr in dict_attributes:
            href_and_pos = (
                base_url + "/results"  + "/" + str(dict_attributes[attr]['courseUid'])
                + "/" + slugify(dict_attributes[attr]['courseStyleName']) + "/"
                + dict_attributes[attr]['raceDatetime'][0:10] + "/"
                + str(dict_attributes[attr]['raceInstanceUid']),
                str(dict_attributes[attr]['raceOutcomeCode'])
                )
            yield href_and_pos



# Now on results page

def find_distances_between_runners(href_and_pos, names_of_runners):

    browser = webdriver.Chrome(options=options)
    browser.get(href_and_pos[0])
    runners_in_results_href = browser.find_elements_by_xpath(
        "//a[contains(@class, 'rp-horseTable__horse__name')]"
        )
    distance_beaten = browser.find_elements_by_xpath(
        "//span[contains(@class, 'rp-horseTable__pos__length')]"
        )
    full_result_runners = []
    result_runners = []
    final_distances_beaten = []
    final_distances_beaten_decimal = []
    for runner in runners_in_results_href:
        slugify_runner_text = slugify((runner.text).rsplit(" ", 1)[0])
        full_result_runners.append(slugify_runner_text)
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
    browser.close()

def calculate_distances_between_runners(extract_date_from_result_href, hrefpos, runners_comments, result_runners, names_of_runners, form_line_list, final_distances_beaten_decimal):

    """
    On result page find distances between runners and
    create row ready for database. 
    """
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
        yield names_and_distance_between_runners_tuple



def take(n, iterable):
    "Return first n items of the iterable as a list"
    return list(itertools.islice(iterable, n))

if __name__ == "__main__":
    A = get_links()
    B = next(A) # List of racecards
    LENB = len(B) #Number of racecards
    C = process_links(B)
    V = 0
    BERT = 0
    # Do this process number of racecards times
    while V < LENB:
        D = next(C) #form profile hrefs
        LEND = len(D)
        Y = next(C) #names_of_runners
        try:
            GR1 = get_rows_in_form_table(D)
            BB = get_result_hrefs_finishing_positions(D)
            GR2 = next(GR1)
            GRH = next(BB)
            FF = find_distances_between_runners(GRH, Y[BERT])
            M = take(2, FF)
            print(len(M[0]))
            d = 0
            z = 0 
            while d <= len(M[0]) - 1:
                cnt = len([i for i in M[1] if i < -5000])
                try:
                    r = int(GRH[1]) - 1
                # deal with PU, UR, DSQ etc
                except ValueError:
                    r = 5000
                # if the runner finished 1st
                if GRH[1] == 1:
                    sum_of_distances = sum(M[1][:z+1])
                    names_and_distance_between_runners_tuple = (
                        GR2[0],
                        GR2[1],
                        GR2[2],
                        GR2[3],
                        Y[BERT],
                        M[0][d],
                        str(sum_of_distances),
                        GR2[4],
                        GR2[5]
                    )
                # if the runner did not finish first
                if GRH[1] != 1:
                    if r == 5000:
                        names_and_distance_between_runners_tuple = (
                            GR2[0],
                            GR2[1],
                            GR2[2],
                            GR2[3],
                            Y[BERT],
                            M[0][d],
                            cnt,
                            GR2[4],
                            GR2[5]
                        )
                    if r != 5000:
                        if z < r:
                            distances_up = M[1][z:r]
                            names_and_distance_between_runners_tuple = (
                               GR2[0],
                               GR2[1],
                               GR2[2],
                               GR2[3],
                               Y[BERT],
                               M[0][d],
                               str(-sum(distances_up)),
                               GR2[4],
                               GR2[5]
                            )
                        if z == r:
                            sum_of_distances = M[1][r]
                            names_and_distance_between_runners_tuple = (
                                GR2[1],
                                GR2[2],
                                GR2[3],
                                GR2[4],
                                Y[BERT],
                                M[0][d],
                                str(sum_of_distances),
                                GR2[4],
                                GR2[5]
                            )
                        if z > r:
                            distances_down = M[1][r:z+1]
                            names_and_distance_between_runners_tuple = (
                                GR2[0],
                                GR2[1],
                                GR2[2],
                                GR2[3],
                                Y[BERT],
                                M[0][d],
                                str(sum(distances_down)),
                                GR2[4],
                                GR2[5]
                            )
                    cnt += 1
                    d += 1
                    z += 1
                    print(names_and_distance_between_runners_tuple)
        except StopIteration:
            pass
        BERT += 1
    V += 1

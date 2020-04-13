import requests
from lxml import html
from lxml.cssselect import CSSSelector
from lxml.etree import fromstring

def test_1():
    r = requests.get('https://www.racingpost.com/racecards/big-race-entries')
    tree = html.fromstring(r.content)

    cards = tree.xpath('//a[@href="/racecards"]/text()')
    for i in cards:
        print(i)

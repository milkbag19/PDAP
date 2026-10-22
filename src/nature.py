import requests, pandas, xml.etree.ElementTree as ET, time
from datetime import datetime, timezone
from urllib.parse import urlsplit
from pathlib import Path
from bs4 import BeautifulSoup
from matplotlib import pyplot as plt

# Setting the data source urls for later use
nature_url='https://nature.ca/whats-on-sitemap1.xml'
wayback_url='https://web.archive.org/cdx/search/cdx?url=nature.ca/en/visit-us/whats-on/listing/*&output=json&fl=original,timestamp,statuscode&filter=statuscode:200'
ONLY_GRAPHS=True

# Cleans the urls from the wayback so comparison is meaningful against the sitemap
def clean_url(url):
    pc = urlsplit(url)
    host = pc.netloc.replace('www.', '')
    path = pc.path.rstrip('/')
    if '/embed' in path:
        path = path.replace('/embed','')

    return "https://"+host+path

def date_to_timestamp(date, format):
    if format == 'sitemap':
        return datetime.fromisoformat(date).astimezone(timezone.utc)
    elif format == 'wayback':
        return datetime.strptime(date, "%Y%m%d%H%M%S").replace(tzinfo=timezone.utc)



###   Nature museum data pull   ###


if not ONLY_GRAPHS:
    # Hitting the nature museum's sitemap for its live exhibits
    nature_req = requests.get(nature_url, params={
        "url":"https://nature.ca/en/visit-us/whats-on/listing/*",
        "output":"json",
        "fl":"original,timestamp,statuscode",
    },headers=None, timeout=120, allow_redirects=True)

    nature_xml = ET.fromstring(nature_req.text)

    # This is messed up but it works
    ns = {'namespace': nature_xml.tag.split('{')[1].split('}')[0]}

    # Iterate over xml and append every english url to the url list
    data = []
    for el in nature_xml.findall('{*}url'):
        if Path('./exhibits.csv').exists():
            continue
        cleaned_url = clean_url(el.find('{*}loc').text)
        last_modified = date_to_timestamp(el.find('{*}lastmod').text, 'sitemap')

        # french... gross
        if '/en/' not in cleaned_url:
            continue

        matched = False
        for exhibit in data:
            if exhibit['exhibit_url'] == cleaned_url:
                if exhibit['last_modified'] == None or last_modified > date_to_timestamp(exhibit['last_modified'], 'sitemap'):
                    exhibit['last_modified'] = last_modified.isoformat()
                matched = True
                break

        if matched == True:
            continue

        test_req = requests.get(cleaned_url, params=None)
        successful_query = test_req.status_code == 200 or test_req.status_code == 300
        
        data.append({"exhibit_url":cleaned_url, "last_modified":last_modified.isoformat(), 'live': successful_query, 'source': 'sitemap', 'first_capture':None})



    if data != []:
        csv = pandas.DataFrame(data).to_csv('exhibits.csv',index=False)

    ###   Wayback Machine data pull   ###

    wayback_req = requests.get(wayback_url, params=None,headers=None, timeout=120, allow_redirects=True)

    for el in wayback_req.json():
        if el[0] == 'original':
            continue

        cleaned_url = clean_url(el[0])
        timestamp = date_to_timestamp(el[1], 'wayback')

        # Unqiueness check against sitemap urls
        matched = False
        for exhibit in data:
            if exhibit['exhibit_url'] == cleaned_url:
                if exhibit['last_modified'] == None or timestamp > date_to_timestamp(exhibit['last_modified'], 'sitemap'):
                    exhibit['last_modified'] = timestamp.isoformat()
                if exhibit.get('first_capture') is None or timestamp < date_to_timestamp(exhibit['first_capture'], 'sitemap'):
                  exhibit['first_capture'] = timestamp.isoformat()
                matched = True
                break
            
        if matched == True:
            continue
        req = requests.get(el[0], params=None,headers=None, timeout=120, allow_redirects=True)
        live = req.status_code == 200

        data.append({'exhibit_url':cleaned_url, 'last_modified': timestamp.isoformat(), 'live':live, 'source':'wayback', 'first_capture':timestamp.isoformat()})

    ###   Writing data to CSV file   ###
    frame = pandas.DataFrame(data)
    if data != []:
        csv = frame.to_csv('exhibits.csv',index=False)

frame = pandas.read_csv('exhibits.csv')
live_count = frame['live'].value_counts()


plt.pie([live_count.get(True), live_count.get(False)], labels=["Online ("+str(live_count.get(True))+")","Offline ("+str(live_count.get(False))+")"])
plt.title("Musuem of Nature exhibit pages ("+str(len(frame))+")")
plt.savefig('online_vs_offline.png')
plt.close()


removed_ex = frame[frame['live'] == False]
# just awful
removals_per_q = pandas.to_datetime(removed_ex['last_modified'], utc=True).dt.to_period('Q').value_counts().sort_index().plot(kind="bar", ylabel="Removed pages by last modified", title="Removed exhibit pages from Nature.ca by Quarter")
plt.savefig('removals_over_time.png')




exhibits = frame
start = pandas.to_datetime(exhibits['first_capture'], utc=True).dt.tz_localize(None)
end = pandas.to_datetime(exhibits['last_modified'], utc=True).dt.tz_localize(None)
end[exhibits['live'] == True] = pandas.Timestamp.today()
start = start.fillna(end)

quart = pandas.period_range('2022Q3', pandas.Timestamp.today().to_period("Q"), freq="Q")
live_per_q = pandas.Series([((start <= quarter.end_time) & (end >= quarter.start_time)).sum() for quarter in quart], index=quart)
graph = live_per_q.plot(kind="bar", ylabel="Live pages", title="Exhibit pages live by Quarter")
plt.savefig("live_per_q.png")



from datetime import datetime

import pytz
import requests

VAC_SUFFIX = ' VAC'
IST_TIMEZONE = pytz.timezone('Asia/Kolkata')
DATE_TIME_FORMAT = '%a, %d %b %Y %H:%M:%S'
CREATED_ON_KEY = 'createdon'
SLOTS_COUNT_KEY = 'slots'
VISA_LOCATION_KEY = 'visa_location'
SLOT_DETAILS_KEY = 'slotDetails'

URL = 'https://app.checkvisaslots.com/slots/v1'
HEADERS = {
    'authority': 'app.checkvisaslots.com',
    'accept': '*/*',
    'accept-language': 'en-US,en;q=0.9',
    'origin': 'chrome-extension://beepaenfejnphdgnkmccjcfiieihhogl',
    'sec-ch-ua': '" Not A;Brand";v="99", "Chromium";v="100", "Google Chrome";v="100"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"macOS"',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'cross-site',
    'user-agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) '
                  'Chrome/100.0.4896.127 Safari/537.36',
    'x-api-key': '1T44QG'
}


def get_slot_info():
    res = requests.get(URL, data={}, headers=HEADERS)
    json_response = res.json()
    all_consular_details = {}
    all_vac_details = {}
    print('Found {} locations (vac counted as separate) from response'.format(len(json_response[SLOT_DETAILS_KEY])))
    for loc_details in json_response[SLOT_DETAILS_KEY]:
        visa_loc = loc_details[VISA_LOCATION_KEY]
        slots_count = int(loc_details[SLOTS_COUNT_KEY])
        created_on_str = loc_details[CREATED_ON_KEY]
        created_on_time = IST_TIMEZONE.localize(datetime.strptime(created_on_str[:-4], DATE_TIME_FORMAT))
        if VAC_SUFFIX not in visa_loc:
            all_consular_details[visa_loc] = (slots_count, created_on_time)
        else:
            all_vac_details[visa_loc] = (slots_count, created_on_time)

    overall_details = {}
    for consulate_loc, consular_details in all_consular_details.items():
        vac_loc = '{}{}'.format(consulate_loc, VAC_SUFFIX)
        vac_details = all_vac_details[vac_loc]
        overall_details[consulate_loc] = (
            consulate_loc, consular_details[0], consular_details[1], vac_details[0], vac_details[1])

    non_zero_slots = list(filter(lambda x: x[1] > 0, overall_details.values()))
    # non_zero_slots = list(filter(lambda x: x[1] >= 0, overall_details.values()))
    non_zero_slots.sort(key=lambda x: (x[2], x[4]), reverse=True)
    return non_zero_slots
